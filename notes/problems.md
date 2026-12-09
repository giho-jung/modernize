# 풀 문제 (problems)

notes/gap.md에서 「올리기를 막는 줄」과 notes/keep.md의 「기능을 깰 수 있는 줄」만 골랐다.
문제마다: 무엇이 막나 · 근거 · 완료 상태 · 확인 방법. 얽힌 문제는 한 묶음으로 푼다.

## 한 묶음으로 함께 푼다 (PRB-1 ~ PRB-3은 서로 얽혀 있다)

Wagtail 2.16이 Django · Pillow 등을 묶고 있어서(P1~P3) 하나만 올릴 수 없다. 목표 판을 새 가상환경에 한 번에 깔고(PRB-1), 그 판에서 import가 깨지는 코드(PRB-2)와 마이그레이션(PRB-3)을 함께 고친다.

### PRB-1. 패키지가 옛 판에 묶여 있다
- 무엇이 막나: Django `<4.1`, Wagtail `<2.17`, Pillow `<10`이라 3.12 · Wagtail 8.1 · Django 6 설치가 안 된다
- 근거: gap P1 · P2 · P3 · P4 (requirements/base.txt:1-5, 원본 wagtail-2.16.3 METADATA)
- 완료 상태: 새 가상환경 `.venv312`(Python 3.12)에 wagtail 8.1 · django 6.0.x · wagtailfontawesome 1.2.x · django-debug-toolbar · django-dotenv가 깔려 있고 `pip check`가 깨끗하다. requirements/base.txt가 이 판을 가리킨다
- 확인 방법: `.\.venv312\Scripts\python.exe -m pip show wagtail django`, `.\.venv312\Scripts\python.exe --version`(3.12), `pip check`

### PRB-2. 코드가 사라진 모듈을 import한다
- 무엇이 막나: `wagtail.core.*`, `wagtail.admin.edit_handlers`, `StreamFieldPanel`/`ImageChooserPanel`/`PageChooserPanel`/`SnippetChooserPanel`, `wagtail.contrib.modeladmin`, `Query` 위치
- 근거: gap C1 · C2 · C3 · C4 · C7 · C13
- 완료 상태: `manage.py check`와 `runserver`가 오류 없이 돈다. 모든 import가 8.1 경로다. modeladmin이 필요하면 한 가지 방법(별도 패키지 또는 스니펫 뷰셋)으로 정리했다
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check`, `python -Wa manage.py check`로 경고 확인

### PRB-3. 마이그레이션과 StreamField 본문
- 무엇이 막나: 마이그레이션이 `wagtail.core.blocks/fields`를 직접 import해 `migrate`가 안 돌 수 있고, StreamField 본문 저장 방식이 바뀐다
- 근거: gap C5 · C6 · D1
- 완료 상태: 새 판에서 `migrate`가 끝나고 `makemigrations --check --dry-run`이 「No changes」이며 본문(body)이 올리기 전과 같다
- 확인 방법: `manage.py migrate`, `makemigrations --check --dry-run`, 블로그 상세 `/blog/wild-yeast/` 본문 텍스트가 같다

## 개별 문제

### PRB-4. 검색이 같은 결과를 내야 한다 (K10 · K11)
- 무엇이 깨질 수 있나: 검색이 `modelsearch`로 분리되어 `/search/?q=bread` 결과가 달라질 수 있다. 올린 뒤 색인을 다시 만들어야 한다
- 근거: gap C7 · C8 · D2 (search/views.py:6,16-40, settings/base.py:179)
- 완료 상태: `/search/?q=bread`가 원본과 같은 여섯 결과(빵 둘 · 블로그 넷), `zzzzqq`는 "No results found"
- 확인 방법: 기능 테스트 K10 · K11, 브라우저에서 `/search/?q=bread`

### PRB-5. ☰ 모바일 메뉴가 JS에 기댄다 (K2)
- 무엇이 막나/깨질 수 있나: jQuery 1.12.4 + bootstrap.js 3.3.7(지원 끝). 판을 올린 뒤에도 접기가 되어야 한다
- 근거: gap F1 · F2 (templates/base.html:42-43, includes/header.html:7)
- 완료 상태: 좁은 창에서 ☰를 누르면 메뉴가 열리고 다시 누르면 닫힌다. 지원 끝난 jQuery 1.12 · IE8용 shim이 화면에서 빠졌거나, 남겼다면 이유가 notes/decisions.md에 있다
- 확인 방법: 브라우저에서 창 폭 좁히고 ☰ 누르기(사람). 테스트는 마크업(`navbar-toggle` · `#main-navigation`)이 그대로인지 본다

### PRB-6. 아이콘 글꼴이 바뀔 수 있다 (K19)
- 무엇이 깨질 수 있나: FontAwesome 글꼴 패키지(wagtailfontawesome 1.1→1.2)
- 근거: gap F4 · T2 (includes/head.html:30-31, footer.html:9-27, breadcrumbs.html:11)
- 완료 상태: 푸터 아이콘 셋과 홈 브레드크럼 아이콘이 그려진다
- 확인 방법: 브라우저에서 푸터 확인(사람)

### PRB-7. 폼 · 이미지 · 블로그 화면이 같아야 한다 (K5~K9 · K12)
- 무엇이 깨질 수 있나: 템플릿 태그와 Wagtail forms · 이미지 렌디션 동작
- 근거: gap T1 · T3 · T4
- 완료 상태: 블로그 목록 · 태그 · 빵 · 매장 · 문의 감사 화면이 keep.md의 값과 같다
- 확인 방법: 기능 테스트 K3~K9 · K12

## 올리지 않은 줄 (이유)

- P6 운영용 패키지(production.txt): 이 챌린지는 로컬 SQLite 유저 화면만 다룬다. 단, requirements를 올릴 때 production.txt가 base를 `-r`로 끌어오므로 깨지지 않는지만 확인한다(범위 밖)
- C9 `USE_L10N`: 화면 영향이 없다. 올리며 경고가 나면 정리한다
- C10 debug-toolbar: 설치만 맞으면 된다. 동작은 이 챌린지가 다루지 않는다
- C11 `unicode_literals` · `pkg_resources` 경고: 화면에 영향이 없다
- C12 `is_open`의 로컬 시각: 원본 버그지만 「지금 동작」을 지키는 것이 목표라 고치지 않는다(K9)
- F3 IE8 shim · F5 Glyphicons: 제거해도 K1~K2에 영향 없음이 확인되면 정리한다. 안 해도 완료 조건에는 영향이 없다
- 관리 화면(/admin/): 범위 밖(요청). 다만 앱이 시작되려면 modeladmin 정리가 필요하다(PRB-2)
