"""기능 중심 테스트의 수집 함수 — 유저가 보는 글 · 순서 · 링크 · 응답만 모은다.

같은 함수를 두 곳에서 쓴다.
- 기대값을 만들 때: 원본(.venv, 태그 legacy-start)에서 한 번만 돌려 tests/expected/facts.json에 쓴다.
- 테스트에서: 지금 판에서 돌려 기대값과 견준다.

Wagtail 2.16과 8.1 양쪽에서 돌아야 하므로 wagtail 모듈은 import하지 않고 apps.get_model로 모델을 얻는다.
HTML의 세부(클래스 · 속성 · 부품 구조)는 보지 않는다. 시각에 따라 바뀌는 값은 시각을 고정한다.
"""
import json
import os
import re
from contextlib import contextmanager
from datetime import datetime
from html.parser import HTMLParser
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core import mail
from django.core.management import call_command

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
EXPECTED_PATH = os.path.join(TESTS_DIR, 'expected', 'facts.json')
FIXTURE_PATH = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures', 'bakerydemo.json')


# ---------------------------------------------------------------- 예제 데이터

def load_example_data():
    """원본 서버와 같은 예제 데이터를 테스트 DB에 넣는다(load_initial_data와 같은 순서, 미디어 복사는 뺀다)."""
    Site = apps.get_model('wagtailcore', 'Site')
    Page = apps.get_model('wagtailcore', 'Page')
    if Site.objects.filter(hostname='localhost').exists():
        Site.objects.get(hostname='localhost').delete()
    if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
        Page.objects.get(title='Welcome to your new Wagtail site!').delete()
    call_command('loaddata', FIXTURE_PATH, verbosity=0)
    call_command('update_index', verbosity=0)


# ---------------------------------------------------------------- HTML에서 유저가 보는 것

class _Page(HTMLParser):
    """보이는 글, 링크(href · 글), 이미지 수, 폼 부품을 모은다."""

    SKIP = {'script', 'style', 'noscript', 'head', 'title'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.links = []           # (href, 글, role)
        self.imgs = 0
        self.fields = []          # (태그, name, type)
        self.options = {}         # select name -> [value]
        self.scripts = []         # script src
        self.sheets = []          # link rel=stylesheet href
        self.buttons = []         # button attrs dict
        self.navs = []            # nav attrs dict
        self.icons = []           # <i class=...> class 문자열
        self.h1 = []
        self._skip = 0
        self._a = None
        self._h1 = False
        self._select = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.SKIP:
            self._skip += 1
        if tag == 'script' and a.get('src'):
            self.scripts.append(a['src'])
        if tag == 'link' and 'stylesheet' in (a.get('rel') or ''):
            self.sheets.append(a.get('href', ''))
        if tag == 'a':
            self._a = [a.get('href'), [], a.get('role')]
        if tag == 'img':
            self.imgs += 1
        if tag == 'button':
            self.buttons.append(a)
        if tag == 'nav':
            self.navs.append(a)
        if tag == 'i' and a.get('class'):
            self.icons.append(a['class'])
        if tag == 'h1':
            self._h1 = True
            self.h1.append('')
        if tag in ('input', 'textarea', 'select') and a.get('name') and a.get('type') != 'hidden':
            self.fields.append((tag, a['name'], a.get('type')))
        if tag == 'select':
            self._select = a.get('name')
            self.options[self._select] = []
        if tag == 'option' and self._select is not None and a.get('value') is not None:
            self.options[self._select].append(a['value'])

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1
        if tag == 'a' and self._a is not None:
            href, parts, role = self._a
            self.links.append((href, _squash(' '.join(parts)), role))
            self._a = None
        if tag == 'h1':
            self._h1 = False
        if tag == 'select':
            self._select = None

    def handle_data(self, data):
        if self._skip:
            return
        self.text.append(data)
        if self._a is not None:
            self._a[1].append(data)
        if self._h1:
            self.h1[-1] += data


def _squash(s):
    return re.sub(r'\s+', ' ', s).strip()


def parse(response):
    p = _Page()
    p.feed(response.content.decode('utf-8'))
    p.visible = _squash(' '.join(p.text))
    return p


def get(client, url, **kwargs):
    r = client.get(url, **kwargs)
    return r, (parse(r) if r.status_code == 200 and 'html' in (r.get('Content-Type') or '') else None)


def _after(text, start, end=None):
    i = text.find(start)
    if i < 0:
        return None
    i += len(start)
    j = text.find(end, i) if end else -1
    return _squash(text[i:j] if j >= 0 else text[i:])


# ---------------------------------------------------------------- 시각 고정

@contextmanager
def fixed_now(year, month, day, hour, minute=0):
    """locations.models가 쓰는 datetime.now()를 고정한다."""
    class _Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(year, month, day, hour, minute)
    with mock.patch('bakerydemo.locations.models.datetime', _Fixed):
        yield


# ---------------------------------------------------------------- 기능마다 수집 함수

def k01_menu(c):
    r, p = get(c, '/')
    return {
        'status': r.status_code,
        'menu': [[t, h] for h, t, role in p.links if role == 'menuitem'],
    }


def k02_toggle(c):
    """☰ 단추가 메뉴(#main-navigation)를 가리키는지. 동작은 브라우저에서 사람이 본다."""
    r, p = get(c, '/')
    toggles = [b for b in p.buttons if b.get('aria-label') == 'Mobile menu']
    out = {'toggle_buttons': len(toggles), 'toggle_label': [b.get('aria-label') for b in toggles]}
    out['targets_menu'] = [
        (b.get('data-target') or b.get('data-bs-target')) for b in toggles]
    out['menu_nav_ids'] = [n.get('id') for n in p.navs if n.get('id') == 'main-navigation']
    return out


def k03_k04_blog_index(c):
    r, p = get(c, '/blog/')
    posts = [[t, h] for h, t, role in p.links
             if h and h.startswith('/blog/') and h != '/blog/' and '/tags/' not in h and t and not t.startswith('Read')]
    tags = [[t, h] for h, t, role in p.links if h and h.startswith('/blog/tags/')]
    # 글마다 날짜와 저자는 visible 글에 순서대로 들어 있다
    return {'status': r.status_code, 'posts': posts, 'tags': tags, 'visible': p.visible}


def k05_tag_yeast(c):
    r, p = get(c, '/blog/tags/yeast/')
    return {'status': r.status_code, 'heading': _after(p.visible, 'Viewing all blog posts by', 'Tracking') or None,
            'visible': p.visible,
            'posts': [[t, h] for h, t, role in p.links if h and h.startswith('/blog/') and '/tags/' not in h and h != '/blog/' and t]}


def k06_tag_missing(c):
    r = c.get('/blog/tags/nope/')
    r2 = c.get('/blog/tags/nope/', follow=True)
    p = parse(r2)
    return {'status': r.status_code, 'location': r.get('Location'),
            'followed_status': r2.status_code,
            'message_shown': 'There are no blog posts tagged with' in p.visible,
            'message': _after(p.visible, 'There are no blog posts tagged with', 'Copyright')[:60] if 'There are no blog posts tagged with' in p.visible else None}


def k07_breads(c):
    Bread = apps.get_model('breads', 'BreadPage')
    r, p = get(c, '/breads/')
    out = {'status': r.status_code, 'index_visible': p.visible, 'breads': {}}
    for b in Bread.objects.live().order_by('title'):
        rr, pp = get(c, b.url)
        out['breads'][b.title] = {
            'url': b.url, 'status': rr.status_code,
            'origin': str(b.origin) if b.origin else None,
            'type': str(b.bread_type) if b.bread_type else None,
            'detail_has_origin': (str(b.origin) in pp.visible) if b.origin else None,
            'detail_has_type': (str(b.bread_type) in pp.visible) if b.bread_type else None,
        }
    return out


def _hours_text(visible):
    return _after(visible, 'Opening hours', 'Address')


def k08_hours(c):
    Loc = apps.get_model('locations', 'LocationPage')
    r, p = get(c, '/locations/')
    out = {'index_status': r.status_code,
           'index_titles': [t for h, t, role in p.links if h and h.startswith('/locations/') and h != '/locations/' and t],
           'locations': {}}
    for loc in Loc.objects.live().order_by('title'):
        rr, pp = get(c, loc.url)
        out['locations'][loc.title] = {'url': loc.url, 'status': rr.status_code, 'hours': _hours_text(pp.visible)}
    return out


def k09_open_status(c):
    Loc = apps.get_model('locations', 'LocationPage')
    times = {
        'Mon 2023-01-02 10:00': (2023, 1, 2, 10),
        'Mon 2023-01-02 23:00': (2023, 1, 2, 23),
        'Sun 2023-01-01 10:00': (2023, 1, 1, 10),
        'Wed 2023-01-04 07:00': (2023, 1, 4, 7),
    }
    out = {}
    for label, t in times.items():
        with fixed_now(*t):
            row = {}
            for loc in Loc.objects.live().order_by('title'):
                _, pp = get(c, loc.url)
                if 'This location is currently open' in pp.visible:
                    row[loc.title] = 'open'
                elif 'Sorry, this location is currently closed' in pp.visible:
                    row[loc.title] = 'closed'
                else:
                    row[loc.title] = '??'
            out[label] = row
    return out


def k10_search_bread(c):
    r, p = get(c, '/search/?q=bread')
    return {'status': r.status_code, 'visible': p.visible,
            'results': [[t, h] for h, t, role in p.links
                        if h and ('/blog/' in h or '/breads/' in h or '/locations/' in h) and t and h not in ('/blog/', '/breads/', '/locations/')]}


def k11_search_none(c):
    out = {}
    for url in ('/search/?q=zzzzqq', '/search/'):
        r, p = get(c, url)
        out[url] = {'status': r.status_code, 'visible': p.visible}
    return out


def k12_contact(c):
    r, p = get(c, '/contact-us/')
    out = {'status': r.status_code, 'visible': p.visible,
           'fields': [[t, n, ty] for t, n, ty in p.fields],
           'purpose_options': p.options.get('purpose')}
    FormSubmission = apps.get_model('wagtailforms', 'FormSubmission')
    before = FormSubmission.objects.count()
    mail.outbox.clear()
    purpose = [v for v in (p.options.get('purpose') or []) if v][:1]
    data = {'subject': 'Hello', 'your_name': 'Test Baker', 'your_email': 'baker@example.com',
            'purpose': purpose[0] if purpose else '', 'body': 'Do you have rye bread?'}
    r2 = c.post('/contact-us/', data)
    p2 = parse(r2)
    out['valid_post'] = {'status': r2.status_code, 'visible': p2.visible,
                         'submissions_added': FormSubmission.objects.count() - before,
                         'emails': [[m.subject, list(m.to), m.from_email] for m in mail.outbox]}
    bad = dict(data); bad['your_name'] = ''
    r3 = c.post('/contact-us/', bad)
    p3 = parse(r3)
    out['invalid_post'] = {'status': r3.status_code,
                           'shows_thanks': "We've received your message" in p3.visible,
                           'shows_required': 'This field is required' in p3.visible,
                           'submissions_added': FormSubmission.objects.count() - before - 1}
    return out


def _api(c, url):
    r = c.get(url)
    return {'status': r.status_code, 'json': json.loads(r.content)}


def k13_api_pages(c):
    first = _api(c, '/api/v2/pages/')
    out = {'list': first, 'page2': _api(c, '/api/v2/pages/?limit=20&offset=20'),
           'too_many': c.get('/api/v2/pages/?limit=100').status_code}
    home_id = first['json']['items'][0]['id']
    out['detail_first'] = _api(c, '/api/v2/pages/%d/' % home_id)
    return out


def k14_api_images_docs(c):
    return {'images': _api(c, '/api/v2/images/?limit=5'), 'documents': _api(c, '/api/v2/documents/')}


def k15_data(c):
    Page = apps.get_model('wagtailcore', 'Page')
    Image = apps.get_model('wagtailimages', 'Image')
    from collections import Counter
    kinds = Counter(Page.objects.values_list('content_type__model', flat=True))
    return {'pages': Page.objects.count(), 'images': Image.objects.count(), 'by_type': dict(sorted(kinds.items()))}


def k16_home(c):
    r, p = get(c, '/')
    return {'status': r.status_code, 'h1': [_squash(h) for h in p.h1],
            'welcome': 'Welcome to the Wagtail Bakery!' in p.visible}


def k17_gallery_about(c):
    out = {}
    for url in ('/gallery/', '/about/'):
        r, p = get(c, url)
        out[url] = {'status': r.status_code, 'h1': [_squash(h) for h in p.h1], 'visible': p.visible}
    return out


def k18_sitemap(c):
    r = c.get('/sitemap.xml')
    locs = sorted(re.findall(r'<loc>([^<]+)</loc>', r.content.decode('utf-8')))
    return {'status': r.status_code, 'urls': locs}


def k19_icons(c):
    r, p = get(c, '/')
    r2, p2 = get(c, '/about/')
    wanted = ('fa-github', 'fa-twitter', 'fa-link')
    return {'footer_icons': {w: any(w in i for i in p.icons) for w in wanted},
            'breadcrumb_home_icon_on_about': any('fa-home' in i for i in p2.icons),
            'fontawesome_stylesheet': any('font' in s and 'awesome' in s for s in p.sheets)}


def k20_map(c):
    Loc = apps.get_model('locations', 'LocationPage')
    loc = Loc.objects.live().order_by('title').first()
    r, p = get(c, loc.url)
    maps = [s for s in p.scripts if s.startswith('https://maps.googleapis.com/maps/api/js?')]
    return {'status': r.status_code, 'map_scripts': len(maps),
            'uses_settings_key': bool(maps) and ('key=' + settings.GOOGLE_MAP_API_KEY) in maps[0],
            'map_callback': bool(maps) and 'callback=initMap' in maps[0]}


FACTS = {
    'K01': k01_menu, 'K02': k02_toggle, 'K03_K04': k03_k04_blog_index, 'K05': k05_tag_yeast,
    'K06': k06_tag_missing, 'K07': k07_breads, 'K08': k08_hours, 'K09': k09_open_status,
    'K10': k10_search_bread, 'K11': k11_search_none, 'K12': k12_contact, 'K13': k13_api_pages,
    'K14': k14_api_images_docs, 'K15': k15_data, 'K16': k16_home, 'K17': k17_gallery_about,
    'K18': k18_sitemap, 'K19': k19_icons, 'K20': k20_map,
}


def load_expected():
    with open(EXPECTED_PATH, encoding='utf-8') as f:
        return json.load(f)


def jsonable(x):
    """JSON으로 왕복해도 같게(튜플 → 리스트)."""
    return json.loads(json.dumps(x, ensure_ascii=False, sort_keys=True))
