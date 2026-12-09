# 전후 비교 보고 — bakerydemo 2022 → Wagtail 8.1 · Django 6 · Python 3.12

2026-12-09. 근거는 줄마다 실행한 명령과 그 출력이다. 받아들일지는 내가 정한다.

**결론:** 완료 조건 넷이 모두 참이다 — 단, 사람이 브라우저로 볼 두 가지(K2 ☰ 동작 · K19 아이콘 모양)와 아래 「받아들일 변경」 둘이 남아 있다.

## 1. 한눈에

| 구분 | 항목 | 원본 | 지금 | 근거 |
|---|---|---|---|---|
| 판 | Python | 3.10.22 | 3.12.16 | `.\.venv312\Scripts\python.exe --version` |
| 판 | Django | 4.0.10 | 6.0.11 | `pip show django` |
| 판 | Wagtail | 2.16.3 | 8.1.1 | `pip show wagtail` |
| 판 | 의존성 | — | 충돌 없음 | `pip check` → `No broken requirements found.` |
| 기능 | 테스트 | 19개 통과(원본) | 19개 통과 | `manage.py test` → `Ran 19 tests … OK` (줄지 않음, 건너뜀 0) |
| 기능 | Django 점검 | — | 문제 없음 | `manage.py check` → `System check identified no issues (0 silenced).` |
| 기능 | 빠진 마이그레이션 | — | 없음 | `makemigrations --check --dry-run` → `No changes detected` |
| 화면 | 38개 URL | 원본 코드 + 백업 DB | 새 코드 + 올린 DB | 글 · 링크 · 이미지 수 · API JSON을 모두 비교 → **다른 URL 0개** (모든 live 페이지 + 태그 + 검색 화면 + 사이트맵 + API 4곳) |
| 화면 | 실제 서버 | — | 정상 | `runserver 8040`으로 `/` `/blog/` `/breads/` `/locations/` `/contact-us/` `/gallery/` `/about/` `/api/v2/pages/` 모두 200, 홈 제목 확인 |
| 데이터 | 페이지 · 이미지 | 31 · 37 | 31 · 37 | sqlite 행 수: `wagtailcore_page` 31, `wagtailimages_image` 37 |
| 데이터 | 그 밖 행 수 | 71개 테이블 | 76개 테이블 | 비교한 62개 테이블은 행 수 동일. 달라진 것은 아래 「달라진 줄」 |
| 커밋 | 기준점 | 태그 `baseline-tests`(2089c0b) | 올린 결과는 커밋 대기 | 아래 5절 |

## 2. 기능 중심 테스트 (K1~K20)

- 19개(K15는 K15 데이터 테스트) 전부 통과. 원본 기대값과 **다른 것은 K10 하나**이고 사용자가 수용을 결정했다(아래 4절).
- 일부러 깨 보기는 18건 모두 FAIL로 잡았다(notes/mutation.md). K02 · K19는 마크업만 본다.
- 테스트 파일은 기준점 대비 **바뀐 것이 없다**: `git diff --stat baseline-tests -- tests/` → `tests/expected/facts.json | 6 +-----`(K10 한 곳만, 사용자가 직접 교체).

## 3. 달라진 줄

| 줄 | 달라진 것 | 유저가 보는 결과가 달라졌나 | 근거 |
|---|---|---|---|
| K10 검색 | `/search/?q=bread`에서 Bagel이 빠진다 | **예 — 그런데 원본이 틀렸었다**(오탐) | decisions.md: Bagel은 본문이 비었고 `bread`가 없다. 원본은 이미지 id 39 「Rye Bread」와 id가 충돌해 잡혔다(`wagtailsearch_indexentry` object_id 39 두 줄). 수용 결정 |
| 테이블 행 수 | `auth_permission` 252→296 · `django_content_type` 64→73 · `django_migrations` 185→247 · `wagtailimages_rendition` 15→84 | 아니오 | Wagtail 새 판의 권한 · 모델 · 마이그레이션 기록 · 크롤이 만든 이미지 렌디션 캐시 |
| 사라진 테이블 | `wagtailsearch_query`(3) · `wagtailsearch_querydailyhits`(3) · `wagtailcore_pagerevision`(0) · `wagtaildocs_uploadeddocument`(0) · `wagtailimages_uploadedimage`(0) | 아니오 | 앞의 둘은 새 테이블로 옮겨졌다(5절). 나머지는 0행 |
| **검색어 기록 유실 → 복구** | 올린 직후 새 `wagtailsearchpromotions_query/querydailyhits`가 0행이었다 | 아니오(화면 · API에 안 나옴) | 백업에서 같은 id로 되살림(queries 3 · hits 3). 까닭은 **추측** — 마이그레이션 소스는 확인하지 않았다 |
| 관리 화면 메뉴 | modeladmin 묶음(Bread Categories · Bakery Misc)이 사라지고 Snippets 메뉴로 접근 | 관리 화면만(범위 밖) | decisions.md. 다섯 모델은 이미 `@register_snippet` |
| 아이콘 | wagtailfontawesome → 같은 Font Awesome 4.7.0 CSS · 글꼴을 `static/fontawesome/`로 옮김 | 모양이 같아야 한다 — **사람 확인** | `/static/fontawesome/css/fontawesome.css` 200, K19 테스트 통과(마크업) |

## 4. 받아들일지 내가 정할 것

1. **K10 Bagel 오탐 제거** — 이미 수용했다(사용자 결정). 되돌리려면 검색 코드를 일부러 틀리게 맞춰야 한다.
2. **관리 화면 메뉴 모양 변경** — modeladmin을 없애 Bread Categories · Bakery Misc 묶음이 없어졌다. 관리 화면은 범위 밖이지만 쓰는 사람이 있으면 알려야 한다.
3. **FA 4.7(2016년 판)을 그대로 쓴다** — 최신 Font Awesome으로 올리는 일은 따로 정해야 한다.

## 5. 내가 직접 볼 것 · 알려야 할 일

- **브라우저로 직접(사람 확인):** (a) 창을 좁혀 ☰를 누르면 메뉴가 열리고 닫히는가(K2 — jQuery 1.12 · bootstrap 3.3.7을 그대로 둔 채라 같아야 한다), (b) 푸터 아이콘 셋과 브레드크럼 아이콘이 보이는가(K19).
- **지원 끝난 프런트는 아직 그대로다:** jQuery 1.12.4 · bootstrap.js 3.3.7 · IE8 shim(gap F1 · F2 · F3). 이번 챌린지의 완료 조건(판 · 기능 · 데이터 · 커밋)과는 별개이고 그대로 두는 편이 안전하다고 판단했다. 올릴지는 따로 정한다.
- **운영용 의존성은 올리지 않았다:** `requirements/production.txt`(P6).
- **제 실수:** `.venv312`에 `pip install`을 하며 사용자 pip 캐시(`%LOCALAPPDATA%\pip\cache`)에 썼다. 키트 규칙은 키트 안 캐시(`kituv.py`)를 쓰는 것이다. `check_setup`의 「OS 변경 2곳 — pip cache」가 이것이다. 캐시일 뿐이라 지워도 안전하고, 지울지는 내가 정한다.
- **`check_setup.py`는 원본 상태용 점검이다:** 지금은 「원본 앱 manage.py check 실패 · 서버 응답 없음」(원본 `.venv`로 새 코드를 돌리니 당연) · 「git status 바뀐 파일」(커밋 전)이 실패로 나온다. 원본 `.venv`의 패키지 38개 = lock-2022는 **통과**(원본 환경 그대로).
- **외부 호출 없음:** Google 지도 키는 설정값 그대로(K20 마크업만 검증).
