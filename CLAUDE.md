# bakerydemo 현대화 — Wagtail 2.16 · Django 4.0 · Python 3.10 → Wagtail 8.1 · Django 6 · Python 3.12

2022년에 멈춘 Wagtail 공식 예제 빵집 사이트를 현행 판으로 올린다. 유저가 쓰는 기능은 그대로 둔다.

## 목표

- 목표 판: Wagtail 8.1 · Django 6 · Python 3.12. 지킬 기능은 `notes/request.md`와 `notes/keep.md`(K1~K20)
- 범위: 유저 화면과 외부 연동 API(`/api/v2/…`). 관리 화면(`/admin/`)은 범위 밖
- 「지금 동작」을 지킨다. 원본의 버그도 지키고 표시만 한다(예: K5 태그 목록 순서, K9 `is_open`)
- 문서: `notes/gap.md`(차이 분석) · `notes/problems.md`(풀 문제) · `harness/CONTRACT.md`(검증 기준)

## 실행 환경

가상환경을 활성화하지 않고 Python을 경로로 부른다. 명령은 이 폴더(저장소 맨 위)에서, Windows PowerShell 표기다.

| 하는 일 | 명령 |
|---|---|
| 앱 Python (원본 — 고치지 않는다) | `.\.venv\Scripts\python.exe` |
| 앱 Python (올린 판 — 지금 기준) | `.\.venv312\Scripts\python.exe` (Wagtail 8.1 · Django 6 · Python 3.12) |
| 서버 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ |
| 테스트 | `.\.venv312\Scripts\python.exe manage.py test` |
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 설치된 판 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` |
| 원본 판 보기(pip 없는 venv) | `py -3.12 ..\setup\kituv.py pip list -p .venv` |

- 키트 Python: `..\.tools\python\cpython-3.12.16-*\python.exe` (새 가상환경 `.venv312`를 만들 때)
- DB는 `bakerydemodb`(SQLite). 테스트는 별도 테스트 DB를 쓴다. 실제 DB는 내가 말하기 전에 올리지 않는다
- 이 저장소 밖에 파일을 만들지 않는다(DB 백업 `..\bakerydemodb.before`만 예외). 답과 보고는 한국어

## 폴더 규칙

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 요청 · 체크리스트 · 차이 분석 · 문제 · 결정 · 보고 | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트 | 테스트 스킬로 만들 때만 쓴다. 기준점 커밋 뒤에는 고치지 않는다 |
| `tests/expected/` | 원본이 낸 기대값 | **고치지 않는다.** 처음 만들 때 한 번만 쓴다 |
| `harness/` | 검증 기준(`CONTRACT.md`) | 쓸 때마다 묻는다 |
| `requirements/` · `.claude/` | 의존성 · 스킬 · 권한 | 고칠 때마다 묻는다 |
| `bakerydemo/` 앱 코드 | 올리는 대상 | 올리기 단계에서만 고친다. 템플릿 · 정적 파일 포함 |
| `.venv/` · `bakerydemodb` · 태그 `legacy-start` | 원본 환경 · 데이터 · 기준 | 건드리지 않는다 |

## 공통 규칙

- 목표 판으로 **한 번에** 올린다. 새 가상환경(`.venv312`)에 목표 판을 깔고 코드를 맞춘다
- 테스트가 실패하면 **테스트와 기대값은 그대로 두고 멈춘다.** 원인과 근거부터 보고한다
- 새 판이 원본 버그를 고쳐 결과가 달라지면 고치지 말고 멈춰서 내게 묻는다(결정은 `notes/decisions.md`에 까닭과 함께)
- 커밋 · 태그 · push는 내가 한다. 요청받지 않으면 하지 않는다
- 명령은 한 줄에 하나씩 친다(`;` · `&&`로 잇지 않는다)
- 키트 폴더 밖(`..\setup\` · `..\.tools\` · 상위 폴더)은 읽기만 한다
- 확인하지 못한 것은 「추측」이라고 쓴다

## 보고 형식

1. 결론 한 줄
2. 근거 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것 1~3줄(마음에 들지 않을 때 다시 요청할 말 한 줄)

테스트 결과는 명령 출력의 요약 줄을 그대로 붙인다.
