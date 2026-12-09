# 일부러 깨 보기 결과 (원본 코드에 버그 하나씩 → 테스트 → git restore)

2026-12-09, 원본(.venv, 19개 테스트 모두 통과 상태)에서. 한 번에 버그 하나만 넣고 `manage.py test`를 돌린 뒤 `git restore`로 되돌렸다. 끝난 뒤 `git status`에 수정된 추적 파일이 없다.

| 기능 | 넣은 버그 (파일) | 결과 | 실패한 테스트 |
|---|---|---|---|
| K01 | 메뉴 순서를 뒤집는다 (navigation_tags.py) | FAIL | k01 외 7개(메뉴는 모든 화면에 있다) |
| K02 | ☰ 단추 `data-target`이 엉뚱한 대상 (header.html) | FAIL | k02 |
| K03 | 블로그 목록을 오래된 순으로 (blog/models.py) | FAIL | k03_k04 |
| K04 | 태그 하나를 빠뜨린다 (blog/models.py) | FAIL | k03_k04 |
| K05 | 태그로 거르지 않는다 (blog/models.py) | FAIL | k05 |
| K06 | 없는 태그를 `/about/`으로 보낸다 (blog/models.py) | FAIL | k06 |
| K07 | 빵 목록에서 원산지를 숨긴다 (breads_index_page.html) | FAIL | k07 |
| K08 | 영업 종료 시각을 숨긴다 (location_page.html) | FAIL | k08 |
| K09 | 영업 상태 판정을 뒤집는다 (locations/models.py) | FAIL | k09 |
| K10 | 검색에서 빵을 뺀다 (search/views.py) | FAIL | k10 |
| K11 | 결과 없음 문구를 바꾼다 (search_results.html) | FAIL | k11 |
| K12 | 감사 문구를 지운다 (form_page_landing.html) | FAIL | k12 |
| K13 | API 목록에 `seo_title` 항목을 더한다 (api.py) | FAIL | k13 |
| K14 | 이미지 API 주소를 바꾼다 (api.py) | FAIL | k14 |
| K15 | — | 해당 없음 | 데이터 개수(페이지 31 · 이미지 37)는 코드 버그가 아니라 데이터로 달라진다. 예제 데이터(fixtures)를 고치면 깨지지만 fixtures는 고치지 않는 파일이라 넣어 보지 않았다 |
| K16 | 홈 제목을 바꾼다 (home_page.html) | FAIL | k16 |
| K17 | 갤러리·소개 제목을 바꾼다 (header-hero.html) | FAIL | k17 |
| K18 | 사이트맵 주소를 없앤다 (urls.py) | FAIL | k18 |
| K19 | 푸터 깃허브 아이콘을 바꾼다 (footer.html) | FAIL | k19 |
| K20 | 지도 키를 바꾼다 (location_page.html) | FAIL | k20 |

- 넣은 18개 모두 FAIL — PASS한 줄 없음. 더할 테스트 제안 없음.
- 한계: K02 · K19는 마크업만 본다. ☰를 눌러 메뉴가 열리는지, 아이콘이 화면에 그려지는지는 사람이 브라우저에서 본다.
- 원본 동작으로 고정한 것: K05 태그 목록의 저장 순서, K09 서버 로컬 시각, K12 필수 이름을 비워도 필드별 오류 문구가 없다(원본이 안 보여 줌).
