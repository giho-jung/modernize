# 차이 분석 (gap) — Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 → Wagtail 8.1 · Django 6 · Python 3.12

조사 방법(2026-12-09): 코드 읽기와 grep(파일:줄), 목표 판 임시 환경(Wagtail 8.1 · Django 6.0.11 · Python 3.12.16)을 스크랩패드에 깔아 모듈 존재를 직접 확인, `uv pip compile`로 의존성 풀이. 앱 코드와 원본 `.venv`는 건드리지 않았다.
표기: **확인** = 명령 출력이나 파일로 봤다 / **추측** = 직접 못 봤고 문서·경험에서 짐작한다(4부에서 올리며 확인).

## 1. 패키지 (올리기를 막는 것)

| # | 막는 것 | 근거 | 요구 범위 / 결과 | 상태 |
|---|---|---|---|---|
| P1 | Django가 4.0 대에 묶임 | requirements/base.txt:1 `Django>=4.0,<4.1` | 목표는 Django 6 → `>=6,<6.1`로 (해결: django 6.0.11) | 확인 |
| P2 | Wagtail이 2.16 대에 묶임 | requirements/base.txt:3 `wagtail>=2.16,<2.17` | 목표 `wagtail==8.1.*` (해결: wagtail 8.1 + Django 6.0.11, Python 3.12에서 39개 패키지) | 확인 |
| P3 | Wagtail 2.16이 Pillow를 묶음 → 3.12 설치 파일 없음 | setup/lock-2022.txt `pillow==9.5.0` | 목표 판 해결 결과 `pillow==13.0.0`. 2.16.3을 그대로 두고 Pillow만 올리는 길은 없다 | 확인 — 원본 .venv의 wagtail-2.16.3 METADATA: `Pillow (<10.0.0,>=4.0.0)` · `Django (<4.1,>=3.2)` · `django-modelcluster (<6.0)` · `django-taggit (<3.0)` · `django-treebeard (<5.0)` |
| P4 | 부속 패키지 판 범위 | requirements/base.txt:2,4,5 | `wagtailfontawesome>=1.1.3,<1.2` → 1.2.1이 8.1과 풀림 · `django-debug-toolbar>=3.2,<4` → 8.0.0 · `django-dotenv==1.4.1` → 1.4.2 | 확인 |
| P5 | 8.1이 새로 끌고 오는 것 | compile 결과 `modelsearch==1.3.2` · `django-tasks==0.12.0` · `django-modelcluster==6.5.1` · `django-taggit==6.1.0` · `django-treebeard==5.3.1` | 검색 색인이 `modelsearch`로 분리됨 — 검색 설정·색인 재생성 영향 | 확인(패키지) / 영향은 **추측** |
| P6 | 운영용 패키지가 낡음 | requirements/production.txt: `elasticsearch==5.5.3` · `boto3==1.9.189` · `google-cloud-storage==1.20.0` · `django-storages>=1.8,<1.9` · `psycopg2>=2.7,<3.0` · `whitenoise>=5.0,<5.1` · `dj-database-url==0.4.1` · `botocore<1.13` · `aws-requests-auth==0.4.0` | Python 3.12 · Django 6과 맞는지 미확인. 챌린지는 로컬 SQLite 화면만 다룬다 | **추측** — 범위 밖으로 둘지 정해야 함 |
| P7 | CI · 런타임 표기가 3.10 | runtime.txt `python-3.10.2`, .travis.yml | 목표 3.12로 표기 갱신 | 확인 |

## 2. 코드 (올리면 import가 깨진다)

| # | 깨지는 것 | 근거 | 목표 판에서 | 상태 |
|---|---|---|---|---|
| C1 | `wagtail.core` 모듈 | base/blocks.py:3, base/models.py:16-17, blog/models.py:14-15, breads/models.py:10-11, locations/models.py:9,11, search/views.py:5, base/templatetags/navigation_tags.py:3, base/management/commands/load_initial_data.py:8, urls.py:9, settings/base.py:60 `'wagtail.core'` | `ModuleNotFoundError: No module named 'wagtail.core'` → `wagtail.blocks` · `wagtail.fields` · `wagtail.models` · `wagtail.urls`, 앱 이름 `wagtail` | 확인 |
| C2 | `wagtail.admin.edit_handlers` | base/models.py:8, blog/models.py:13, breads/models.py:7, locations/models.py:10 | `ModuleNotFoundError` → `wagtail.admin.panels` | 확인 |
| C3 | `StreamFieldPanel` · `ImageChooserPanel` · `PageChooserPanel` · `SnippetChooserPanel` | base/models.py:14,19,60,129-130,253-277,320-321,356-357; blog/models.py:18,38,82-83,156; breads/models.py:127-128,174; locations/models.py:13,123,169-170 | `wagtail.snippets.edit_handlers` 모듈 없음(확인), `wagtail.images.edit_handlers`에는 비교 클래스만 남고 `ImageChooserPanel` 없음(확인) → 모두 `FieldPanel`로 | 확인 |
| C4 | `wagtail.contrib.modeladmin` | base/wagtail_hooks.py:1-2,71-72, settings/base.py:57 | `ModuleNotFoundError` — 별도 패키지(wagtail-modeladmin)로 가거나 스니펫 뷰셋으로 옮겨야 함. 관리 화면은 이 챌린지 범위 밖이나, 앱이 켜지려면 훅과 설정을 정리해야 한다 | 확인(모듈 없음) |
| C5 | 마이그레이션이 옛 경로를 직접 import | base/migrations/0001_initial.py:8-9(+58,72,87,89,118), 0002:6-7, blog/migrations/0001:10-11, 0003:6-7, breads/migrations/0001:8-9, 0003:6-7, locations/migrations/0001:9-10, 0003:6-7 | `wagtail.core.blocks` · `wagtail.core.fields` import 실패 → 마이그레이션이 로드되지 않아 `migrate`가 막힘. 경로를 `wagtail.blocks` · `wagtail.fields`로 바꿔야 한다(`wagtail updatemodulepaths` 같은 codemod) | 확인(모듈 없음) / 마이그레이션 로드 실패는 **추측**(4부에서 확인) |
| C6 | StreamField 저장 방식 | base/models.py:124,174,306,350, blog/models.py:70, breads/models.py:101, locations/models.py:142 — `use_json_field` 없음. 8.1은 `use_json_field`를 "무시, 옛 마이그레이션 호환용"으로만 받는다(wagtail/fields.py:111,118) | DB의 본문(StreamField)이 문자열 저장(2022)이면 JSON 열로 바뀌는 마이그레이션이 필요하다. 본문이 안 깨지는지가 데이터 위험 | 확인(시그니처) / 데이터 변환은 **추측** |
| C7 | `Query` 모델 이동 | search/views.py:6 `from wagtail.search.models import Query`, :37-40 `Query.get` · `add_hit` | 8.1의 `wagtail/search/models.py`에는 `Query` 클래스가 없고 `wagtail/contrib/search_promotions/models.py`에만 있다(확인) → import 경로와 사용법 확인 필요 | 확인(위치) / 사용법은 **추측** |
| C8 | 검색 백엔드 설정 | settings/base.py:179-184 `'wagtail.search.backends.database'`, search/views.py:16-35 블로그·빵·매장을 따로 검색해 id로 합침 | 검색이 `modelsearch`로 분리됨(P5) — 백엔드 경로·`.search()` 동작이 같은지 | **추측** |
| C9 | `USE_L10N` | settings/base.py:152 | Django 5.0에서 제거됨(설정은 무시되나 경고·정리 대상) | **추측**(Django 릴리스 노트 기억) |
| C10 | `django-debug-toolbar` 훅 | urls.py:5,23 `import debug_toolbar` · `__debug__/`, settings/base.py:66, MIDDLEWARE 첫 줄 | 8.0.0으로 풀리지만 DEBUG가 꺼진 운영에서도 import한다 — 설정에 따라 `INTERNAL_IPS` 등 | **추측** |
| C11 | `from __future__ import unicode_literals`, `pkg_resources` 경고 | base/models.py:1, blog/models.py:1, 마이그레이션들 · wagtailfontawesome가 `pkg_resources` 사용(원본 .venv에서 UserWarning 출력) | 동작에는 무관하나 3.12에서 정리 대상. `pkg_resources`는 setuptools 신판에서 제거되는 중 | 확인(경고 출력) |
| C12 | `datetime.now()` 서버 로컬 시각 | locations/models.py:185 `is_open` | Django 6 · Python 3.12에서도 동작하나 `USE_TZ=True`와 어긋난 원본 버그 — **고치지 않는다**(K9) | 확인 |
| C13 | 사이트 루트 · 라우팅 | urls.py:9,29 `wagtail_urls`, navigation_tags.py:17 `Site.find_for_request` | `wagtail.core.urls` → `wagtail.urls`(C1에 포함) | 확인 |

## 3. 템플릿

| # | 깨질 수 있는 것 | 근거 | 위험 | 상태 |
|---|---|---|---|---|
| T1 | `{% load wagtailcore_tags %}` · `pageurl` · `richtext` 등 | templates 전반(예: tags/top_menu.html:1, blog/blog_index_page.html:2) | 태그 라이브러리 이름은 유지되는 것으로 알지만 8.1 직접 확인은 안 함 | **추측** |
| T2 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | includes/head.html:30-31 | wagtailfontawesome 1.2.1이 8.1과 풀림(P4). 태그가 그대로인지 미확인 | **추측** |
| T3 | `{% load wagtailimages_tags %}` `{% image %}` | blog_index_page.html:2 등 | 이미지 렌디션(Pillow 13 · Willow 1.12) 렌더링이 같은지 | **추측** |
| T4 | 폼 템플릿 | base/form_page.html:15-56 `{{ form }}` 필드 순회, `{% csrf_token %}` | Wagtail forms 8.1의 폼 필드 · 감사 화면 로직이 같은지 | **추측** |

## 4. 프런트 (지원 끝난 JS)

| # | 막는 것 | 근거 | 위험 | 상태 |
|---|---|---|---|---|
| F1 | jQuery 1.12.4 | templates/base.html:42 `js/jquery-1.12.4.min.js` | 유지보수 끝난 판. K2 ☰ 메뉴가 의존 | 확인 |
| F2 | bootstrap.js 3.3.7 | base.html:43, includes/header.html:7 `data-toggle="collapse" data-target="#main-navigation"` | 위와 같음. 판을 올려도 ☰ 접기가 계속 되는지 [사람 확인] | 확인 |
| F3 | IE8용 html5shiv · respond | includes/head.html:46-47 | IE8은 쓰지 않는다 — 제거 후보. 지워도 K1~K2에 영향 없는지 확인 | 확인 |
| F4 | FontAwesome 글꼴 아이콘 | includes/footer.html:9-27 `fa fa-github/twitter/link`, tags/breadcrumbs.html:11 `fa fa-home`, wagtailfontawesome(P4) | 글꼴 패키지가 바뀌면 아이콘이 사라질 수 있다(K19) | 확인(사용처) / 영향 **추측** |
| F5 | Glyphicons | search/search_box.html:8 `glyphicon glyphicon-search`, static/fonts/glyphicons-halflings-* | Bootstrap 3 전용 — 올릴 때 같이 쓰는지 | 확인(사용처) |

## 5. 데이터

| # | 위험 | 근거 | 위험 | 상태 |
|---|---|---|---|---|
| D1 | DB 올리기 | bakerydemodb(SQLite) — 페이지 31, 이미지 37(셋업 점검) | 8.1 마이그레이션이 2.16 DB를 한 번에 올려야 한다. 판을 건너뛰는 업그레이드 경로 위험 | **추측** — 막히면 판을 나눠 올린다 |
| D2 | 검색 색인 | wagtailsearch 색인 테이블(2.16 구조) vs modelsearch(8.1) | 마이그레이션 뒤 색인을 다시 만들어야 `/search/`가 같은 결과를 낸다 | **추측** |
| D3 | 지워질 데이터 | — | 올리는 동안 삭제되는 데이터가 있는지(예: 지원이 끝난 앱의 테이블) 미확인 | **추측** |

## 6. 테스트

| # | 위험 | 근거 | 상태 |
|---|---|---|---|
| X1 | 저장소에 테스트가 없다 | `git ls-files | grep -i test` → 결과 없음 | 확인 |
| X2 | `setup.cfg`는 flake8 설정뿐 | setup.cfg:1-4 `[flake8] max-line-length=120`, 테스트 설정 없음 | 확인 |

## 읽는 법

- **올리기를 막는 줄:** P1 · P2 · P3 · P4 · C1 · C2 · C3 · C4 · C5.
- **기능을 깰 수 있는 줄:** C6(본문) · C7 · C8(K10 검색) · F1 · F2(K2) · F4(K19) · T2~T4 · D1 · D2.
- 위험 기능 매핑은 notes/problems.md에서 정한다.
