# WIKIof 플러그인 시작 가이드

WIKIof 플러그인을 쓰면 Claude Code 에서 내 WIKIof 문서를 찾아보고 물어볼 수 있습니다. 문서를 내려받거나 붙여 넣을 필요가 없습니다.

## 1. 준비하기

- WIKIof 계정
- Claude Code
- Python 3.8 이상

Python 은 없어도 됩니다. 플러그인을 설치한 뒤 `/wikiof:hello` 를 입력하면 확인하고, 없으면 물어본 다음 설치하거나 설치 방법을 알려 줍니다.

직접 확인하려면 터미널(Windows 는 PowerShell)에 아래를 입력합니다.

```
python3 --version
```

`Python 3.8` 이상이 나오면 됩니다. 나오지 않으면 설치해 주세요.

- **Windows:** Microsoft Store 에서 「Python Install Manager」를 설치합니다. 새 PowerShell 창에서 `python` 을 한 번 실행한 뒤 다시 확인합니다.
- **Mac:** python.org/downloads 에서 설치 파일을 받아 설치합니다. 그다음 응용 프로그램의 Python 폴더에서 `Install Certificates.command` 를 실행합니다.

설치한 뒤에는 Claude Code 를 껐다가 새 터미널에서 다시 켜 주세요.

## 2. 플러그인 설치하기

Claude Code 에 아래 두 줄을 한 줄씩 입력합니다.

```
/plugin marketplace add 313DEVGRP/Java-Service-Tree-Framework-Multi-Agent-Plugin
/plugin install wikiof@313devgrp
```

설치가 끝나면 Claude Code 를 다시 켭니다.

## 3. 로그인하기

처음이라면 `/wikiof:hello` 를 입력하세요. 준비가 됐는지 확인하고 로그인부터 첫 질문까지 차례로 안내합니다. 직접 하려면 아래 순서대로 합니다.

1. Claude Code 에 `/wikiof:login` 을 입력합니다.
2. 명령을 실행해도 되는지 물으면 허용합니다.
3. 브라우저가 열리면 평소처럼 WIKIof 에 로그인합니다. 이미 로그인되어 있으면 바로 다음 화면이 나옵니다.
4. "Claude Code 에 WIKIof 문서를 연결할까요?"가 나오면 [허용]을 누릅니다. "WIKIof 문서가 연결됐어요."가 보이면 창을 닫고 Claude Code 로 돌아옵니다.
5. 볼 워크스페이스를 방향키(↑ ↓)로 고르고 Enter 를 누릅니다. **내 워크스페이스**와 **공유받은 워크스페이스**가 나오며, 하나뿐이면 묻지 않습니다.

로그인은 최대 30일 동안 유지됩니다. 비밀번호를 Claude 대화창에 적지 마세요.

## 4. 물어보기

평소 말하듯이 물어보면 됩니다. "WIKIof 에서"를 붙여 주세요.

- WIKIof 에서 휴가 규정 찾아줘
- WIKIof 에서 지난 회의 때 정한 일정 알려줘
- WIKIof 문서에서 계약 해지 조건을 찾아 정리해줘

고른 워크스페이스의 문서만 찾아 출처와 함께 답합니다. 대화를 새로 시작하면 볼 워크스페이스를 다시 고릅니다.

다른 곳을 보려면 "WIKIof 워크스페이스 바꿔줘"라고 말합니다.

## Codex 에서 쓰기

터미널에 아래 두 줄을 한 줄씩 입력한 뒤 Codex 를 새로 시작합니다.

```
codex plugin marketplace add 313DEVGRP/Java-Service-Tree-Framework-Multi-Agent-Plugin
codex plugin add wikiof@313devgrp
```

1. Codex 에 "WIKIof 에 로그인해줘"라고 말합니다. 명령을 실행해도 되는지 물으면 허용합니다.
2. 브라우저에서 로그인하고 [허용]을 누릅니다.
3. 볼 워크스페이스를 고르고 "WIKIof 에서 휴가 규정 찾아줘"처럼 물어봅니다.

## Gemini(Antigravity CLI)에서 쓰기

터미널에 아래 한 줄을 입력한 뒤 `agy` 를 새로 시작합니다.

```
agy plugin install https://github.com/313DEVGRP/Java-Service-Tree-Framework-Multi-Agent-Plugin
```

"WIKIof 에 로그인해줘"라고 말한 뒤 Codex 와 같은 순서로 쓰면 됩니다.

로그인 정보는 Claude Code · Codex · Antigravity 가 같이 씁니다. 한쪽에서 로그아웃하면 모두 로그아웃됩니다.

## 5. 알아두기

- 질문하면 관련 있는 부분만 찾아 읽습니다.
- 문서의 글자만 읽습니다. 그림 · 차트는 읽지 못하니 중요한 내용은 원래 문서에서 확인해 주세요.
- 찾은 문서 내용은 답을 만들기 위해 Claude 로 전달됩니다.
- 플러그인은 문서를 읽기만 하며, 고치거나 지우지 않습니다.
- 공유가 끝난 워크스페이스는 더 이상 검색할 수 없습니다.

## 6. 잘 안 될 때

| 증상 | 해결 방법 |
|---|---|
| 로그인이 필요하다고 나와요 | `/wikiof:login` 을 다시 실행합니다. |
| 브라우저가 열리지 않아요 | Claude Code 화면에 나온 주소를 복사해 브라우저에서 엽니다. |
| 문서를 찾지 못해요 | 문서에 나오는 낱말을 넣어 다시 묻고, 고른 워크스페이스가 맞는지 확인합니다. |
| 볼 권한이 없다고 나와요 | 공유한 분에게 공유가 끝났는지 확인합니다. |
| Python 을 찾을 수 없다고 나와요 | 1번을 다시 확인하고 Claude Code 를 다시 켭니다. |

로그아웃하려면 "WIKIof 로그아웃해줘"라고 말합니다. 이 PC 에 저장된 로그인 정보가 지워집니다.
