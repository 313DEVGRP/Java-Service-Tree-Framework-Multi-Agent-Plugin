---
name: login
description: Claude Code 를 WIKIof 에 로그인하고 볼 워크스페이스를 고른다
disable-model-invocation: true
allowed-tools:
  - Skill(wikiof:check)
  - Skill(wikiof:check *)
  - AskUserQuestion
  - Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
  - Bash(python "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
  - PowerShell(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
  - PowerShell(python "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code)
---

# WIKIof 로그인

1. Bash 도구로 실행한다. Bash 도구가 없으면 같은 명령을 PowerShell 도구로 실행한다. `python3` 이 실행되지 않으면 `python` 을 쓴다. timeout 은 300000 으로 주고, 백그라운드로 돌리지 않는다.

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/search.py" --login --client claude-code
   ```

2. 브라우저가 열리면 사용자가 WIKIof 에 로그인하고 연결 화면에서 [허용]을 누른다. 비밀번호나 토큰을 대화에 적어 달라고 하지 않는다.
3. 로그인이 끝나면 같은 결과에 워크스페이스 목록이 나온다. 다른 말 없이 바로 AskUserQuestion 을 띄워 방향키로 고르게 한다. 목록을 글로 적어 답하게 하지 않는다.
   - question 은 "어느 워크스페이스를 볼까요?", header 는 "워크스페이스", multiSelect 는 false.
   - 선택지는 목록 순서대로, label 은 이름, description 은 "내 워크스페이스" 또는 "공유받음". 이름이 같은 것이 있으면 description 에 ID 앞 8자를 붙인다.
   - 선택지는 한 번에 4개까지다. 5개 이상이면 3개와 "다른 워크스페이스 보기"를 보여 주고, 그것을 고르면 나머지를 같은 방식으로 보여 준다.
   - 한 개뿐이면 묻지 않고 그것을 쓴다. 한 개도 없으면 볼 수 있는 워크스페이스가 없다고 알린다.
4. 고른 워크스페이스의 ID 를 이 대화에서 계속 쓴다. "이제 ○○ 문서를 물어보세요"라고 한 줄로 알린다.

로그인에 실패하면 이렇게 한다.

- 종료 코드 5(거부했거나 시간이 지남): 이유를 한 줄로 알리고 다시 로그인할지 묻는다. 종료 코드는 말하지 않는다.
- 그 밖이거나 Python 이 실행되지 않음: `wikiof:check` 스킬에 막힌 단계 · 종료 코드 · 나온 문구 · 해 본 일을 넘기고, 돌아온 원인과 할 일을 쉬운 말로 알린다.
- 같은 문제로 두 번 막히거나 사용자가 고칠 수 없는 원인이면 되풀이하지 않는다. 돌아온 "문의할 때 보낼 내용"을 보여 주고 WIKIof 에 문의하라고 알린다.
