"""기능 중심 테스트 — notes/keep.md의 K1~K20을 지킨다.

기대값은 tests/expected/facts.json이다. 2022년 원본(태그 legacy-start, .venv)이 실제로 낸 출력이고,
옳은 동작이 아니라 「지금 동작」이다. 원본의 버그도 그대로 지키고 아래에 [원본 동작]으로 표시했다.
이 파일과 기대값은 기준점 커밋 뒤에 고치지 않는다.

한 테스트 = keep.md의 한 줄. 테스트 이름 앞 번호가 keep.md의 번호다.
"""
from django.test import TestCase

from . import helpers as h


class FeatureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        h.load_example_data()
        cls.expected = h.load_expected()

    def check(self, key, fn):
        actual = h.jsonable(fn(self.client))
        self.assertEqual(actual, self.expected[key], 'feature %s changed' % key)

    # 메뉴: 홈의 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About 여섯 항목이 이 순서로 나오고 링크로 간다
    def test_k01_menu_items_and_links(self):
        self.check('K01', h.k01_menu)

    # ☰ 메뉴: 좁은 화면용 ☰ 단추가 메뉴(#main-navigation)를 가리킨다 (동작은 브라우저에서 사람이 본다)
    def test_k02_mobile_menu_button_points_at_menu(self):
        self.check('K02', h.k02_toggle)

    # 블로그 순서와 태그: 글 여섯이 최신순으로, 태그 여덟이 알파벳순으로 나온다
    def test_k03_k04_blog_order_and_tags(self):
        self.check('K03_K04', h.k03_k04_blog_index)

    # 블로그 태그 누르기: yeast 글 셋만 남는다. [원본 동작] 목록은 날짜순이 아니라 저장된 순서다
    def test_k05_tag_page_keeps_only_that_tag(self):
        self.check('K05', h.k05_tag_yeast)

    # 없는 태그: /blog/로 302 이동하고 안내 문구가 뜬다
    def test_k06_unknown_tag_redirects_to_blog(self):
        self.check('K06', h.k06_tag_missing)

    # 빵: 빵마다 원산지와 종류가 보인다(목록 11개와 상세)
    def test_k07_breads_origin_and_type(self):
        self.check('K07', h.k07_breads)

    # 매장 영업시간: 매장마다 요일별 영업시간이 보인다(여섯 매장)
    def test_k08_location_opening_hours(self):
        self.check('K08', h.k08_hours)

    # 영업 상태 문구: 시각을 고정해 open/closed 문구를 매장마다 본다. [원본 동작] 서버 로컬 시각 기준
    def test_k09_location_open_closed_message(self):
        self.check('K09', h.k09_open_status)

    # 검색: bread를 검색하면 맞는 글 · 빵이 나온다
    def test_k10_search_finds_matching_pages(self):
        self.check('K10', h.k10_search_bread)

    # 검색 없음: 결과가 없으면 No results found, 검색어가 없으면 안내 문구
    def test_k11_search_without_results(self):
        self.check('K11', h.k11_search_none)

    # 문의: 폼을 채워 보내면 감사 화면이 뜨고, 빠뜨리면 감사 화면이 뜨지 않는다
    def test_k12_contact_form_thank_you(self):
        self.check('K12', h.k12_contact)

    # 외부 연동 API 목록: 항목 이름과 값이 그대로다. [원본 동작] 페이지 id는 DB 번호
    def test_k13_api_pages(self):
        self.check('K13', h.k13_api_pages)

    # 외부 연동 API 이미지 · 문서: 응답이 그대로다
    def test_k14_api_images_and_documents(self):
        self.check('K14', h.k14_api_images_docs)

    # 데이터: 페이지 31 · 이미지 37, 유형별 개수가 그대로다
    def test_k15_example_data_counts(self):
        self.check('K15', h.k15_data)

    # 홈: 제목 Welcome to the Wagtail Bakery!가 보인다
    def test_k16_home_title(self):
        self.check('K16', h.k16_home)

    # 갤러리 · 소개 화면이 열린다
    def test_k17_gallery_and_about(self):
        self.check('K17', h.k17_gallery_about)

    # 사이트맵이 같은 주소 목록을 낸다
    def test_k18_sitemap(self):
        self.check('K18', h.k18_sitemap)

    # 푸터 · 브레드크럼 아이콘이 그려진다(글꼴 아이콘 마크업과 스타일시트)
    def test_k19_footer_and_breadcrumb_icons(self):
        self.check('K19', h.k19_icons)

    # 매장 지도: Google 지도 스크립트가 설정한 키로 붙는다
    def test_k20_location_map_script(self):
        self.check('K20', h.k20_map)
