#!/usr/bin/env python3
"""WIKIof 벡터 검색 — 로그인한 사용자의 워크스페이스에서 질문과 뜻이 가까운 문서 조각을 찾는다(읽기 전용). 의존성 0(표준 라이브러리).

사용:
  python3 search.py --login                                # 브라우저로 로그인한 뒤 워크스페이스 목록 출력
  python3 search.py --workspaces                           # 내 워크스페이스 · 공유받은 워크스페이스 목록
  python3 search.py "<질문>" --workspace <목록의 ID> [-k 8] [--per-doc 2] [--min-cos 0.55] [--max-chars 600] [--phrase "<구>"] [--json]
  python3 search.py - --workspace <목록의 ID>               # 질문을 표준 입력(UTF-8)으로
  python3 search.py --logout                               # 이 PC 의 로그인 정보 삭제

주소는 https://www.wikiof.com 이다. 환경 변수 WIKIOF_URL 로 바꿀 수 있고(http 는 localhost 만), 한 번 로그인하면 로그아웃할 때까지 그 주소를 쓴다.
로그인 정보는 ~/.config/wikiof/auth.json 에 둔다. 문서는 저장하지 않는다.

종료 코드: 0 조회함(결과 0건 포함) · 2 사용법 · 3 서버에 닿지 못함 · 4 응답 모양이 다름 · 5 로그인 필요 · 6 볼 수 없는 워크스페이스
"""
import argparse
import base64
import hashlib
import json
import math
import os
import re
import secrets
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

DEFAULT_URL = "https://www.wikiof.com"
AUTH_PATH = Path.home() / ".config" / "wikiof" / "auth.json"
LOGIN_API = "/auth-anon/api/wikiof/agent/login"
TOKEN_API = "/auth-anon/api/wikiof/agent/token"
RESULT_PAGE = "/auth-anon/api/wikiof/agent/result"
WORKSPACES_API = "/auth-user/api/wikiof/workspaces"
SEARCH_API = "/auth-user/ai-core/ai/search/"
WORKSPACE_ID = re.compile(r"^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$")
MAX_QUERY = 2000
FETCH_K = 50
TIMEOUT_S = 30
LOGIN_WAIT_S = 240

EXIT_USAGE, EXIT_UNREACHABLE, EXIT_SCHEMA, EXIT_LOGIN, EXIT_FORBIDDEN = 2, 3, 4, 5, 6


class Fail(Exception):
    def __init__(self, code, message):
        Exception.__init__(self, message)
        self.code = code


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """리다이렉트를 따라가지 않는다(토큰이 다른 주소로 나가지 않게)."""

    def redirect_request(self, *args):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def saved_url():
    try:
        return str(json.loads(AUTH_PATH.read_text(encoding="utf-8"))["url"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def base_url():
    url = (os.environ.get("WIKIOF_URL") or saved_url() or DEFAULT_URL).strip().rstrip("/")
    u = urllib.parse.urlsplit(url)
    local = u.hostname in ("localhost", "127.0.0.1")
    if not u.hostname or u.path or u.query or u.fragment or "@" in u.netloc or not (u.scheme == "https" or (u.scheme == "http" and local)):
        raise Fail(EXIT_USAGE, "WIKIOF_URL 은 https://호스트 꼴이어야 합니다(http 는 localhost 만)")
    return url


def call(what, url, body=None, token=None):
    headers = {"Accept": "application/json", "User-Agent": "wikiof-plugin"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    try:
        with OPENER.open(urllib.request.Request(url, data=data, headers=headers), timeout=TIMEOUT_S) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise Fail(EXIT_LOGIN, "로그인이 필요합니다. /wikiof:login 을 실행하세요.")
        if e.code == 403:
            raise Fail(EXIT_FORBIDDEN, "이 워크스페이스를 볼 권한이 없습니다. 공유가 끝났는지 확인하세요.")
        raise Fail(EXIT_UNREACHABLE, "%s 실패(HTTP %d)" % (what, e.code))
    except OSError as e:
        raise Fail(EXIT_UNREACHABLE, "%s 실패: %s" % (what, getattr(e, "reason", e)))
    try:
        return json.loads(raw.decode("utf-8"))
    except ValueError:
        raise Fail(EXIT_SCHEMA, "%s 응답이 JSON 이 아닙니다" % what)


def save_auth(auth):
    AUTH_PATH.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(AUTH_PATH.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(auth, f)
        os.replace(tmp, str(AUTH_PATH))
    except OSError:
        os.unlink(tmp)
        raise


def load_token(url):
    try:
        auth = json.loads(AUTH_PATH.read_text(encoding="utf-8"))
        ok = auth["url"] == url and auth["expires_at"] > time.time() * 1000
        token = auth["token"]
    except (OSError, ValueError, KeyError, TypeError):
        ok = False
    if not ok:
        raise Fail(EXIT_LOGIN, "로그인이 필요합니다. /wikiof:login 을 실행하세요.")
    return token


def login(url, client=None):
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).decode("ascii").rstrip("=")
    got = {}
    extra = {"client": client} if client else {}

    def exchange(code):
        r = call("로그인", url + TOKEN_API, {"code": code, "code_verifier": verifier})
        try:
            save_auth({"url": url, "token": r["token"], "expires_at": r["expires_at"]})
        except (KeyError, TypeError):
            raise Fail(EXIT_SCHEMA, "로그인 응답의 모양이 기대와 다릅니다")
        except OSError as e:
            raise Fail(EXIT_USAGE, "로그인 정보를 저장하지 못했습니다: %s" % e)

    class Callback(BaseHTTPRequestHandler):
        timeout = 5

        def do_GET(self):
            u = urllib.parse.urlsplit(self.path)
            q = urllib.parse.parse_qs(u.query)
            ok = u.path == "/callback" and secrets.compare_digest(q.get("state", [""])[0].encode(), state.encode()) and bool(q.get("code") or q.get("error"))
            if not ok:
                self.send_error(400)
                return
            status = "cancelled"
            if q.get("code"):
                try:
                    exchange(q["code"][0])
                    status = "done"
                except Fail as e:
                    got["error"] = e
                    status = "failed"
            else:
                got["error"] = Fail(EXIT_LOGIN, "연결을 거부해 로그인하지 않았습니다. 다시 연결하려면 /wikiof:login 을 실행하세요.")
            got["finished"] = True
            self.send_response(302)
            self.send_header("Location", url + RESULT_PAGE + "?" + urllib.parse.urlencode({"status": status, **extra}))
            self.send_header("Content-Length", "0")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Callback)
    try:
        address = url + LOGIN_API + "?" + urllib.parse.urlencode({"port": server.server_address[1], "state": state, "code_challenge": challenge, **extra})
        print("브라우저에서 WIKIof 로그인을 마치세요. 창이 열리지 않으면 이 주소를 여세요:\n" + address, flush=True)
        webbrowser.open(address)
        server.timeout = 1
        deadline = time.time() + LOGIN_WAIT_S
        while not got and time.time() < deadline:
            server.handle_request()
    finally:
        server.server_close()
    if "error" in got:
        raise got["error"]
    if not got:
        raise Fail(EXIT_LOGIN, "로그인이 끝나지 않았습니다. 다시 실행하세요.")
    print("로그인했습니다.")


def workspaces(url, token):
    rows = call("워크스페이스 목록", url + WORKSPACES_API, token=token)
    if not isinstance(rows, list):
        raise Fail(EXIT_SCHEMA, "워크스페이스 목록의 모양이 기대와 다릅니다")
    return [{"id": r["workspace"], "name": r.get("name") or "", "mine": bool(r.get("mine"))}
            for r in rows if isinstance(r, dict) and WORKSPACE_ID.match(str(r.get("workspace")))]


def allowed_workspace(url, token, workspace):
    if not workspace or not WORKSPACE_ID.match(workspace):
        raise Fail(EXIT_USAGE, "--workspace 에 --workspaces 목록의 ID 를 넣으세요")
    for w in workspaces(url, token):
        if w["id"] == workspace:
            return w
    raise Fail(EXIT_FORBIDDEN, "내 워크스페이스나 공유받은 워크스페이스가 아닙니다. --workspaces 로 목록을 다시 확인하세요.")


def chunks(what, url, token, workspace, body):
    hits = call(what, url + SEARCH_API + workspace["id"].replace("-", "_"), body, token)
    try:
        return [to_result(h) for h in hits]
    except (KeyError, TypeError, ValueError, AttributeError):
        raise Fail(EXIT_SCHEMA, "%s 응답의 모양이 기대와 다릅니다" % what)


def to_result(hit):
    meta = hit.get("metadata") or {}
    title, page, chunk = str(meta.get("title") or "(제목 없음)"), meta.get("page_no"), meta.get("chunk_index")
    return {
        "cos": round(2 * float(hit["score"]) - 1, 4),
        "title": title,
        "node_seq": meta.get("node_seq"),
        "page_no": page,
        "chunk_index": chunk,
        "chunk_count": meta.get("chunk_count"),
        "chunk_kind": meta.get("chunk_kind"),
        "cite": "[WIKIof: %s%s #%s]" % (title, "" if page is None else " p.%s" % page, chunk),
        "content": str(hit["content"]).strip(),
    }


def pick(rows, k, per_doc, min_cos, phrase):
    phrase = " ".join((phrase or "").split()).casefold()
    picked, counts = [], {}
    for r in sorted(rows, key=lambda r: -r["cos"]):
        doc = r["node_seq"] if r["node_seq"] is not None else r["title"]
        if r["cos"] < min_cos or phrase not in " ".join(r["content"].split()).casefold():
            continue
        if per_doc and counts.get(doc, 0) >= per_doc:
            continue
        counts[doc] = counts.get(doc, 0) + 1
        picked.append(r)
        if len(picked) == k:
            break
    return picked


def print_workspaces(rows):
    print("# 워크스페이스 %d개" % len(rows))
    for w in rows:
        print("%s · %s · %s" % (w["id"], "내 워크스페이스" if w["mine"] else "공유받음", w["name"]))


def setup_io():
    for stream in (sys.stdout, sys.stderr):
        try:
            if stream.isatty():
                stream.reconfigure(errors="replace")
            else:
                stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def run(args):
    if args.logout:
        try:
            AUTH_PATH.unlink()
        except FileNotFoundError:
            pass
        print("이 PC 의 로그인 정보를 지웠습니다.")
        return
    url = base_url()
    if args.login:
        login(url, args.client)
        print_workspaces(workspaces(url, load_token(url)))
        return
    if args.workspaces:
        rows = workspaces(url, load_token(url))
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=1))
            return
        print_workspaces(rows)
        return
    query = sys.stdin.buffer.read().decode("utf-8", "replace") if args.query == "-" else args.query
    query = (query or "").strip()
    if not query or len(query) > MAX_QUERY:
        raise Fail(EXIT_USAGE, "질문이 비었거나 %d자를 넘습니다" % MAX_QUERY)
    if not 1 <= args.k <= 50 or not 0 <= args.per_doc <= 50 or args.max_chars < 0:
        raise Fail(EXIT_USAGE, "-k 는 1~50, --per-doc 은 0~50, --max-chars 는 0 이상이어야 합니다")
    if not (math.isfinite(args.min_cos) and 0 <= args.min_cos <= 1):
        raise Fail(EXIT_USAGE, "--min-cos 는 0~1 이어야 합니다")
    token = load_token(url)
    workspace = allowed_workspace(url, token, args.workspace)
    started = time.time()
    results = chunks("검색", url, token, workspace, {"query": query, "topK": FETCH_K})
    results = pick(results, args.k, args.per_doc, args.min_cos, args.phrase)
    took = int((time.time() - started) * 1000)
    for r in results:
        r["truncated"] = bool(args.max_chars) and len(r["content"]) > args.max_chars
        if r["truncated"]:
            r["content"] = r["content"][: args.max_chars]
    if args.json:
        print(json.dumps({"workspace": workspace, "min_cos": args.min_cos, "took_ms": took, "hits": results}, ensure_ascii=False, indent=1))
        return
    if not results:
        print("# 결과 없음 — 워크스페이스 %s · cos ≥ %.2f 인 조각 0건" % (workspace["name"], args.min_cos))
        return
    print("# WIKIof 벡터 검색 · 워크스페이스 %s · %d건(문서당 %s) · cos ≥ %.2f · %dms" % (workspace["name"], len(results), args.per_doc or "제한 없음", args.min_cos, took))
    for i, r in enumerate(results, 1):
        where = "쪽 없음" if r["page_no"] is None else "p.%s" % r["page_no"]
        print("[%d] cos %.3f · %s · %s · #%s/%s · %s" % (i, r["cos"], r["title"], where, r["chunk_index"], r["chunk_count"], r["chunk_kind"] or ""))
        print("    인용: %s" % r["cite"])
        body = r["content"].replace("\r\n", "\n").replace("\n", "\n    ")
        print("    " + body + (" …(잘림)" if r["truncated"] else ""))


def main(argv=None):
    setup_io()
    ap = argparse.ArgumentParser(description="WIKIof 벡터 검색(읽기 전용)")
    ap.add_argument("query", nargs="?", help='질문. "-" 이면 표준 입력에서 읽는다')
    ap.add_argument("--workspace", help="검색할 워크스페이스 ID(--workspaces 목록의 값)")
    ap.add_argument("-k", type=int, default=8, help="결과 조각 수(1~50, 기본 8). 가장 가까운 조각 50개를 받아 그 안에서 고른다")
    ap.add_argument("--per-doc", type=int, default=2, help="한 문서에서 가져올 조각 수 상한(0 = 제한 없음, 기본 2)")
    ap.add_argument("--min-cos", type=float, default=0.55, help="코사인 유사도 하한(기본 0.55)")
    ap.add_argument("--max-chars", type=int, default=600, help="조각 본문을 이 글자 수에서 자른다(0 = 자르지 않음)")
    ap.add_argument("--phrase", help="받은 조각 중 본문에 이 구가 그대로 든 것만(ID · 고유 이름 찾기)")
    ap.add_argument("--json", action="store_true", help="JSON 으로 출력")
    ap.add_argument("--client", choices=["claude-code", "codex", "agy"], help="로그인 화면에 보일 도구")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--login", action="store_true", help="브라우저로 로그인")
    mode.add_argument("--logout", action="store_true", help="이 PC 의 로그인 정보 삭제")
    mode.add_argument("--workspaces", action="store_true", help="내 워크스페이스 · 공유받은 워크스페이스 목록")
    try:
        run(ap.parse_args(argv))
    except Fail as e:
        print(str(e), file=sys.stderr)
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
