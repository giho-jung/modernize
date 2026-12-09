# 지킬 기능 체크리스트 (keep)

형식: 유저가 하는 일 → 보이는 결과. 기대값은 2022년 원본(태그 legacy-start, .venv, 예제 데이터)이 실제로 낸 값이다.
확인 방법: 원본 DB 복사본에 Django 테스트 클라이언트로 GET(2026-12-09). ☰ 단추 동작은 브라우저에서 사람이 눌러 보는 항목이라 [사람 확인]으로 표시했다.

## 요청의 여덟 줄 (notes/request.md)

- K1 메뉴: 홈 `/`을 열면 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About 여섯 항목이 이 순서로 나오고, 각 링크로 해당 화면에 간다
- K2 ☰ 메뉴: 좁은 화면에서 ☰ 단추(`navbar-toggle`, `data-toggle="collapse"`, 대상 `#main-navigation`)를 누르면 메뉴가 열린다 [사람 확인 — 마크업은 테스트, 동작은 브라우저]
- K3 블로그 순서: `/blog/`에 글 여섯이 `date_published` 최신순으로 나온다 — Icelandic Baking Show(2019-03-21) → Desserts with Benefits(02-24) → Bread and Circuses(02-14) → Joy of (Baking) Soda(02-08) → Sliced Bread(02-02) → Tracking Wild Yeast(01-12)
- K4 블로그 태그: `/blog/`에 태그 여덟이 알파벳순으로 나온다 — baking, dessert, fermentation, fire, grain, sandwich, soda, yeast. 링크는 `/blog/tags/<slug>`
- K5 태그 누르기: `/blog/tags/yeast/`에 "Viewing all blog posts by yeast"와 yeast 태그 글 셋(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda)만 남는다. **원본 동작:** 이 목록은 날짜순이 아니라 저장된 순서(Jan 12 → Feb 14 → Feb 8)다 — 버그로 표시하고 그대로 지킨다
- K6 없는 태그: `/blog/tags/nope/`은 `/blog/`로 302 이동한다(안내 메시지 포함)
- K7 빵: `/breads/`와 빵 상세에서 빵마다 원산지(Origin)와 종류(Type)가 보인다 — Anadama: United States (New England)/Yeast bread, Anpan: Japan/Sweet bun, Appam: India (Kerala)↵Sri Lanka/Varies widely, Arepa: South America (Northern)/Cornbread, Bagel: Polish/Ashkenazi Jewish/Yeast bread, Baguette: France/Yeast bread, Bammy: Jamaica/Flatbread, Bazin: Libya/Unleavened bread, Bhakri: India↵Pakistan/Unleavened Flatbread, Black bread: Scandinavia/Rye bread, Bolani: Afghanistan/Flatbread (열한 개, 11개 모두 live)
- K8 매장 영업시간: 매장 상세(예: `/locations/new-york/` = Hof)에 요일별 영업시간이 보인다 — Hof: MON 8 a.m.-6 p.m. · TUES/WED 8 a.m.-8 p.m. · THUR/FRI 8 a.m.-5 p.m. · SAT/SUN Closed. 매장 여섯: Akranes, Hof, Höfn, Reykjavik, Selfoss, Vik(`/locations/` 제목순)
- K9 영업 상태 문구: 지금 시각이 영업시간 안이면 "This location is currently open", 아니면 "Sorry, this location is currently closed" (`datetime.now()` 기준 — 시각 의존, 테스트는 시각을 고정한다). **원본 동작:** `is_open`이 서버 로컬 시각을 쓰고 `closed` 표시는 보지 않는다
- K10 검색 맞음: `/search/?q=bread`에 "You searched for “bread”"와 Bagel Bread · Black bread(빵) · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread(블로그, "Blog post:" 표시)가 나온다. **[8.1 변경 수용 2026-12-09]** 원본의 Bagel은 이미지 id 충돌로 인한 오탐이었다 — 올린 뒤에는 Bagel이 빠진 다섯이 정답이다(notes/decisions.md)
- K11 검색 없음: `/search/?q=zzzzqq`는 "No results found". `/search/`(검색어 없음)도 200
- K12 문의 보내기: `/contact-us/`에 폼(Subject · Your Name · Your Email · Purpose · Body, 전부 필수)이 있고, 모두 채워 보내면 감사 화면 "Thanks! We've received your message and will get back to you shortly."가 뜬다
- K13 API 목록: `/api/v2/pages/`가 200, `meta.total_count` 30, 항목 키 `id` · `meta` · `title`, `meta`는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`. 첫 항목은 id 60 `base.HomePage` "Welcome to the Wagtail Bakery!". **원본 동작:** 페이지 id는 DB 번호 그대로(60 …)이고 `detail_url`은 `http://127.0.0.1:8000/…`
- K14 API 이미지·문서: `/api/v2/images/`가 200, `total_count` 37, 항목 키 `id` · `meta` · `title`. `/api/v2/documents/`는 200, `total_count` 0, 항목 없음. `/api/v2/pages/?limit=100`은 400(한 번에 20까지)
- K15 데이터: DB에 페이지 31(Root 포함)과 이미지 37이 있다. 페이지 유형별: HomePage 1 · BreadsIndexPage 1 · BreadPage 11 · LocationsIndexPage 1 · LocationPage 6 · BlogIndexPage 1 · BlogPage 6 · GalleryPage 1 · FormPage 1 · StandardPage 1

## 요청에 없어 더한 줄 (화면을 둘러보다 찾음)

- K16 홈: `/`에 제목 "Welcome to the Wagtail Bakery!"가 보인다
- K17 갤러리 · 소개: `/gallery/` · `/about/`이 200으로 열린다
- K18 사이트맵: `/sitemap.xml`이 200으로 열린다
- K19 푸터 아이콘: 푸터에 github · twitter · link 아이콘이 FontAwesome 글꼴 글자(`fa fa-github` 등)로 그려진다 [사람 확인 — 올리면 글꼴 패키지가 바뀐다]
- K20 매장 지도: 매장 상세에 Google 지도 스크립트가 `GOOGLE_MAP_API_KEY`로 붙는다(키는 설정값 — 외부 호출이라 테스트는 마크업만)
