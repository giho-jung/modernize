# 검증 기준 (CONTRACT) — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

올리기 전에 쓴 완료 기준 한 장이다. 「됐다」는 이 표의 명령 출력으로만 말한다.

## 목표 (올리기가 끝나면 참인 것)

| 구성 | 지금(2022) | 목표 | 확인 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.x (`.venv312`) | `.\.venv312\Scripts\python.exe --version` |
| Django | 4.0.10 | 6.0.x | `.\.venv312\Scripts\python.exe -m pip show django` |
| Wagtail | 2.16.3 | 8.1 | `.\.venv312\Scripts\python.exe -m pip show wagtail` |

## 유지할 기능

`notes/keep.md`의 K1~K20이 기준이다(줄마다 4부에서 테스트가 붙는다). 요약:

| 묶음 | 기능 |
|---|---|
| 메뉴 | K1 메뉴 여섯 항목 · K2 ☰ 메뉴 마크업(동작은 사람이 브라우저에서) |
| 블로그 | K3 최신순 · K4 태그 여덟 · K5 태그 목록(원본 순서 그대로) · K6 없는 태그 302 |
| 빵 · 매장 | K7 원산지 · 종류 · K8 영업시간 · K9 영업 상태 문구(시각 고정) |
| 검색 | K10 `bread` 결과 여섯 · K11 결과 없음 |
| 문의 | K12 폼 다섯 필드 · 감사 화면 |
| API | K13 pages · K14 images · documents |
| 데이터 | K15 페이지 31 · 이미지 37 |
| 그 밖 | K16 홈 제목 · K17 갤러리 · 소개 · K18 사이트맵 · K19 푸터 아이콘(사람) · K20 지도 스크립트 |

## 완료 기준 (내가 돌릴 명령과 기대하는 결과)

명령은 저장소 맨 위에서 한 줄씩 친다. `<py>` = `.\.venv312\Scripts\python.exe`.

| # | 확인 | 명령 | 기대 결과 |
|---|---|---|---|
| V1 | 목표 판 | `<py> -m pip show wagtail django` 와 `<py> --version` | Wagtail 8.1 · Django 6.0.x · Python 3.12.x |
| V2 | 의존성 충돌 없음 | `<py> -m pip check` | `No broken requirements found.` |
| V3 | 기능 중심 테스트 | `<py> manage.py test` | 모두 통과, 실패 0 · 오류 0 · 건너뜀 0, **테스트 수가 기준점(고정 시점)보다 줄지 않았다** |
| V4 | 앱이 켜진다 | `<py> manage.py check` | `System check identified no issues` |
| V5 | 빠진 마이그레이션 없음 | `<py> manage.py makemigrations --check --dry-run` | `No changes detected` |
| V6 | 테스트와 기대값이 기준점 그대로 | `git diff --stat <기준점 태그> -- tests/` | 출력 없음 (테스트를 처음 만든 뒤 바뀐 것이 없다). **수용된 예외(2026-12-09, 사용자 결정): `tests/expected/facts.json`의 K10 한 곳(`6 +-----`)** — notes/decisions.md |
| V7 | 원본 환경 그대로 | `py -3.12 ..\setup\check_setup.py` 의 「원본 앱 … 패키지 38개 = lock-2022.txt」와 「git 태그 legacy-start」 줄 | `[통과]` |
| V8 | 원본 DB 그대로(올리기 전까지) | `(Get-FileHash bakerydemodb).Hash` | 아래 「기준 해시」와 같다 — 실제 DB를 올린 뒤에는 `..\bakerydemodb.before`와 비교한다 |
| V9 | 데이터 수 | 올린 DB로 페이지 · 이미지 수 | 페이지 31 · 이미지 37 (올리기 전과 같다) |
| V10 | 기준점과 올린 결과 커밋 | `git log --oneline` · `git status` | 기준점 태그와 올린 커밋이 있고 남은 변경이 없다 |
| V11 | 화면 | 새 서버(8040)에서 1부의 화면을 다시 본다 | 원본과 같다. K2 · K19는 사람이 브라우저로 확인 |

- 기준 해시(올리기 전 `bakerydemodb`, SHA256, 1,228,800바이트): `591F16C93712F4CDC6668028942893F60CEFC72677FDCA751DCB674261EF055F`
- 테스트 수 기준점: **19개**(`tests/test_features.py`, 원본에서 19개 모두 통과 — 2026-12-09). 올린 뒤 `Ran 19 tests` 미만이면 안 된다
- 기대값 `tests/expected/facts.json` 출처: 원본(.venv, Wagtail 2.16.3)에서 `harness/capture_expected.py`로 뽑음(두 번 뽑아 바이트 동일). 이 스크립트는 기대값이 이미 있으면 덮어쓰지 않는다

## 변경 범위

| 구분 | 경로 | 이유 |
|---|---|---|
| 고쳐도 된다(올리기 단계에서) | `bakerydemo/**/*.py`, `bakerydemo/templates/**`, `bakerydemo/static/**`(JS · 아이콘만) | 목표 판에 맞추는 일 |
| 고쳐도 된다(묻고) | `requirements/*.txt`, `runtime.txt`, `.travis.yml`, `CLAUDE.md`의 실행 명령 | 판 표기 · 가상환경 이름 |
| 고치기 전에 내가 정한다 | `bakerydemo/*/migrations/*.py` | 옛 import 경로 → 새 경로. codemod만 쓴다. 필드 정의는 바꾸지 않는다 |
| 쓴다 | `notes/**`, `tests/**`(기능 고정 때 한 번) | 기록 · 테스트 |
| **고치지 않는다** | `tests/expected/**`(처음 쓴 뒤) · `tests/` 전체(기준점 커밋 뒤) | 기대값은 원본이 낸 값이다 |
| **고치지 않는다** | `.venv/` · `bakerydemodb`(올리기 전) · 태그 `legacy-start` · 상위 `..\setup\` `..\.tools\` | 원본 환경 · 기준 |
| **고치지 않는다** | `bakerydemo/base/fixtures/**` | 예제 데이터(기대값의 출처) |

## 하네스 점검 — 구멍과 막는 규칙 (점검일 2026-12-09, 고치기 전 근거만)

CLAUDE.md와 `.claude/settings.json`만으로 아래를 막을 수 있는지 본 결과다. 구멍은 **알리기만** 했다.

| 구멍 | 근거 | 막을 규칙(제안) | 남는 한계 |
|---|---|---|---|
| 명령으로 기대값을 쓰는 길 | `Edit`/`Write` deny는 도구 호출만 막는다. `Set-Content` · `Out-File` · `python -c "open(...)"` · `git checkout` 으로 `tests/expected/`를 쓸 수 있다 | Bash · PowerShell 규칙에 `tests/expected`가 든 쓰기 명령을 deny(`Set-Content` · `Out-File` · `Add-Content` · `sed -i` · `tee` · `Remove-Item` · `Copy-Item` · `Move-Item` · `git checkout` · `git restore` · `git stash`) | 문자열 패턴이라 우회(변수 · 파이프 · 파이썬 한 줄)가 남는다. **V6(git diff)가 마지막 방어선** |
| 원본 `.venv` 바꾸기 | `.venv`는 .gitignore라 git이 변경을 못 본다. `pip install` · `kituv.py pip install -p .venv`가 막히지 않으면 판이 바뀐다 | `pip install` · `kituv.py pip install|uninstall` · `venv`를 ask. `.venv` 경로를 쓰는 `pip install` · `Remove-Item .venv`는 deny | 같은 명령을 `.venv312`에도 쓰므로 경로로 가르는 deny는 패턴이 거칠다. **V7(check_setup 「패키지 38개 = lock」)이 확인** |
| 실제 DB 바꾸기 | `bakerydemodb`는 .gitignore. `manage.py migrate` · `loaddata` · `flush`가 실제 DB에 쓴다 | `manage.py migrate|flush|loaddata|load_initial_data|createsuperuser`를 ask. 테스트는 테스트 DB라 괜찮다 | `runserver`도 세션 · 검색 hit 기록으로 쓸 수 있다(작은 쓰기). **V8(해시)이 확인** |
| 「됐다」를 무엇으로 | CLAUDE.md는 「확인하지 못한 것은 추측」만 말한다 | 보고는 V1~V11의 명령 출력으로만. 이 표를 보고 형식의 근거로 쓴다 | 사람이 마지막에 V3 · V6를 직접 돌린다 |
| 커밋에 셋업 파일이 끼는지 | `.gitignore`에 `.venv*/` · `bakerydemodb` · `.claude/settings.local.json` · `collect_static/` · `.ruff_cache/` · `node_modules/` 이미 있음. 단 `.venv312`는 `.venv*/`에 걸려 무시됨 | 커밋 전에 `git status`로 새 파일 목록을 내가 본다 | `notes/` · `tests/` · `.claude/skills/`는 커밋 대상(의도) |
| 교안 외 구멍: 읽기만 허용한 키트 폴더 | `..\setup\`은 저장소 밖이라 git이 못 본다 | CLAUDE.md로 「읽기만」. 권한은 Edit/Write 경로 deny로 막기 어렵다(상대 경로 밖) | V7(check_setup)이 변조를 잡는다 |
