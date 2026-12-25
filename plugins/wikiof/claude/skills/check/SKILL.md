---
name: check
description: WIKIof 플러그인의 Python · 서버 · 로그인 상태를 support-expert 서브에이전트가 확인하고, 막혔으면 원인과 해결 방법을 돌려준다. /wikiof:hello 의 첫 확인과, 로그인 · 조회가 막혔을 때 쓴다. 막혔을 때는 인자로 막힌 단계 · 종료 코드 · 나온 문구 · 해 본 일을 넘긴다. 문서 검색에는 쓰지 않는다.
user-invocable: false
context: fork
agent: wikiof:support-expert
background: false
allowed-tools:
  - Bash(python3 --version)
  - Bash(python3 -B "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --workspaces)
  - Bash(python --version)
  - Bash(python -B "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --workspaces)
  - Bash(uname -s)
  - Bash(winget --version)
  - Bash(brew --version)
  - Bash(curl.exe --version)
  - Bash(echo CHECK-DONE)
  - PowerShell(python3 --version)
  - PowerShell(python3 -B "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --workspaces)
  - PowerShell(python --version)
  - PowerShell(python -B "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --workspaces)
  - PowerShell(uname -s)
  - PowerShell(winget --version)
  - PowerShell(brew --version)
  - PowerShell(curl.exe --version)
  - PowerShell(echo CHECK-DONE)
---

아래 점검 결과를 읽고 상태를 판정해, 정해진 형식으로 돌려준다.

## 받은 상황

$ARGUMENTS

비어 있으면 처음 확인이다.

## 점검 결과

```!
python3 --version
python3 -B "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --workspaces
python --version
python -B "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --workspaces
uname -s
winget --version
brew --version
curl.exe --version
echo CHECK-DONE
```

`python3` 과 `python` 으로 같은 확인을 한 번씩 한 것이다. 버전이 3.8 이상인 첫 번째 것만 읽는다. 없는 명령의 오류 문구는 정상이다. 순서대로 이렇게 나온다.

1. Python 버전
2. 워크스페이스 목록(`ID · 내 워크스페이스 또는 공유받음 · 이름`). 로그인이 안 됐거나 막혔으면 그 이유. 로그인이 안 된 상태에서는 서버까지 확인하지 않는다

## 판정

위에서부터 보고 처음 맞는 것을 고른다.

- `Python 없음`: 3.8 이상인 Python 이 없다. 구분은 `winget` 버전이 나오면 `windows-winget`, `uname` 이 Darwin 이고 `brew` 버전이 나오면 `mac-brew`, Darwin 이면 `mac`, Linux 면 `linux`, 나머지는 `windows`.
- `준비됨`: 워크스페이스 목록이 나왔다.
- `로그인 필요`: "로그인이 필요합니다"가 나왔다.
- `막힘`: 그 밖.

받은 상황이 있으면 점검이 정상으로 나와도 받은 문구를 원인 표에서 찾아 함께 알린다.

## 원인과 해결 방법

처음 맞는 줄을 고른다.

| 확인한 것 | 원인 | 해결 방법 |
|---|---|---|
| 문구에 `CERTIFICATE_VERIFY_FAILED` | Python 에 인증서가 없음 | Mac 은 응용 프로그램의 Python 폴더에서 `Install Certificates.command` 를 실행한다. 회사 네트워크면 관리자에게 문의한다 |
| 문구가 "연결을 거부해…" | 연결 화면에서 [거부]를 누름 | 다시 로그인해 [허용]을 누른다 |
| 문구가 "로그인이 끝나지 않았습니다…" | 4분 안에 로그인을 마치지 못함 | 다시 로그인한다. 브라우저가 열리지 않으면 화면에 나온 주소를 직접 연다 |
| 받은 문구의 주소가 `https://www.wikiof.com` 이 아니고 그 주소가 열리지 않음 | 다른 주소로 연결됨 | 그 주소를 쓰려던 것이면 서버가 켜져 있는지 본다. 아니면 환경 변수 `WIKIOF_URL` 이 있으면 지우고, 없으면 "WIKIof 로그아웃해줘"라고 한 뒤 다시 로그인한다 |
| 로그인 화면이나 문구에 404 | 이 서버에 플러그인 로그인 기능이 없음 | 사용자가 고칠 수 없다. WIKIof 에 문의한다 |
| 문구가 "… 실패: …" 또는 "실패(HTTP 5xx)" | 인터넷이 끊겼거나 WIKIof 가 응답하지 않음 | 브라우저에서 https://www.wikiof.com 이 열리는지 보고, 열리지 않으면 잠시 뒤 다시 한다 |
| 문구가 "WIKIOF_URL 은 https://…" | 환경 변수의 주소 모양이 잘못됨 | 환경 변수 `WIKIOF_URL` 을 지운다 |
| 문구에 "JSON 이 아닙니다" 또는 "모양이 기대와 다릅니다" | 플러그인과 서버의 버전이 맞지 않음 | 플러그인을 최신으로 바꾸고, 그래도 같으면 WIKIof 에 문의한다 |

## 돌려줄 형식

- 상태: `준비됨` · `로그인 필요` · `Python 없음` · `막힘` 가운데 하나
- Python: 찾은 이름(`python3` 또는 `python`). 없으면 위의 구분
- 워크스페이스: `준비됨`이면 이름 · 내 워크스페이스/공유받음 · ID 를 나온 순서대로 모두. ID 를 줄이지 않는다

`막힘`이거나 받은 상황이 있으면 더한다.

- 원인: 한 줄. 표에 없으면 짐작하지 않고 "원인을 찾지 못했습니다"
- 근거: 점검 결과에서 나온 값
- 할 일: 사용자가 할 일을 순서대로
- 다시 시작할 단계: 준비 확인 · 로그인 · 워크스페이스 목록 가운데 하나
- 문의할 때 보낼 내용: 막힌 단계 / 해 본 일 / 나온 문구 / Python 버전
