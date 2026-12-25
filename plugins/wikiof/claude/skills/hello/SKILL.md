---
name: hello
description: WIKIof 플러그인을 처음 쓰는 사람을 준비 확인부터 로그인, 워크스페이스 선택, 첫 질문까지 안내한다
disable-model-invocation: true
allowed-tools:
  - Skill(wikiof:check)
  - Skill(wikiof:check *)
  - Read
  - AskUserQuestion
  - Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
  - Bash(python "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
  - PowerShell(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
  - PowerShell(python "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
---

# WIKIof 시작 안내

한 번에 한 단계만 안내한다. 이미 끝난 단계는 건너뛰고, 명령이나 종료 코드 같은 말은 사용자에게 하지 않는다.

1. "WIKIof 문서를 Claude Code 에서 물어볼 수 있게 준비하겠습니다."라고 한 줄로 알린다.
2. "준비가 됐는지 확인하겠습니다."라고 알리고 `wikiof:check` 스킬을 인자 없이 부른다. 지원 전문가가 확인한 결과가 돌아온다. 직접 확인하지 않는다.
   - `준비됨`: 3번을 건너뛰고 받은 워크스페이스 목록으로 4번을 한다.
   - `로그인 필요`: 3번으로 간다.
   - `Python 없음`: 「Python 설치」로 간다.
   - `막힘`: 「막혔을 때」 2번으로 간다.
3. 로그인한다. "브라우저가 열리면 WIKIof 에 로그인하고 [허용]을 눌러 주세요. 열리지 않으면 화면에 나온 주소를 직접 여세요."라고 먼저 알린 뒤 `${CLAUDE_PLUGIN_ROOT}/claude/skills/login/SKILL.md` 를 Read 로 읽고 그 1~2번을 따른다. Python 은 2번에서 받은 이름을 쓴다. 실패하면 「막혔을 때」로 간다.
4. 나온 목록으로 같은 파일의 3번대로 워크스페이스를 고르게 한다. 고른 ID 를 이 대화에서 계속 쓴다.
5. 끝났다고 알리고 바로 해볼 질문을 세 개만 보여 준다. 다른 기능은 늘어놓지 않는다.
   - WIKIof 에서 ○○ 찾아줘
   - WIKIof 문서에서 ○○ 내용을 정리해줘
   - WIKIof 워크스페이스 바꿔줘

## Python 설치

`mac-brew` 와 `windows-winget` 이면 AskUserQuestion 으로 "Python 이 필요합니다. 설치할까요?"를 묻는다. 선택지는 "설치"와 "직접 설치하기"다. "설치"를 고른 때만 맞는 명령을 Bash 도구로 실행한다. Bash 도구가 없으면 PowerShell 도구를 쓴다. timeout 은 600000 으로 준다.

```bash
winget install --exact --id Python.Python.3.13 --scope user --silent --accept-package-agreements --accept-source-agreements
```

```bash
brew install python
```

- 설치되면 "Claude Code 를 끄고 새 터미널에서 다시 켠 뒤 `/wikiof:hello` 를 한 번 더 입력해 주세요."라고 알리고 멈춘다.
- "직접 설치하기"를 고르거나, 설치에 실패하거나, 그 밖의 경우면 아래를 알리고 멈춘다. 관리자 비밀번호가 필요한 명령은 대신 실행하지 않는다.
  - `windows` · `windows-winget`: python.org/downloads 에서 받아 설치한다. 설치 첫 화면에서 "Add python.exe to PATH"를 켠다.
  - `mac` · `mac-brew`: python.org/downloads 에서 받아 설치하고, 응용 프로그램의 Python 폴더에서 `Install Certificates.command` 를 실행한다.
  - `linux`: `sudo apt install python3` 처럼 배포판에 맞는 명령을 터미널에서 직접 실행한다.

## 막혔을 때

1. "어디서 막혔는지 확인하겠습니다."라고 알리고 `wikiof:check` 스킬에 막힌 단계 · 종료 코드 · 나온 문구 · 해 본 일을 넘긴다. 방금 확인한 결과가 `막힘`이면 다시 부르지 않고 그 결과를 쓴다.
2. 돌아온 원인과 할 일을 쉬운 말로 알린다. 돌아온 내용에 없는 원인을 보태지 않는다.
3. 사용자가 해결했다고 하면 처음이 아니라 막힌 단계부터 이어서 한다.
4. 같은 단계에서 두 번 막히거나 사용자가 고칠 수 없는 원인이면 되풀이하지 않는다. 돌아온 "문의할 때 보낼 내용"을 그대로 복사할 수 있게 보여 주고 WIKIof 에 문의하라고 알린다.

비밀번호나 토큰을 대화에 적어 달라고 하지 않는다.
