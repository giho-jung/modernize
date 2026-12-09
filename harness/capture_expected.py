"""원본이 낸 출력에서 기대값(tests/expected/facts.json)을 한 번 뽑는다.

- 원본에서만 돈다: Wagtail 2.16.3이고, 앱 코드가 태그 legacy-start와 같아야 한다(아니면 멈춘다).
- 이미 있는 기대값은 덮어쓰지 않는다. 처음 한 번만 쓴다.
- 실제 DB(bakerydemodb)는 건드리지 않는다. 테스트 DB를 만들고 예제 데이터를 넣어 그 출력에서 뽑는다.

실행(저장소 맨 위에서): .\\.venv\\Scripts\\python.exe harness\\capture_expected.py [출력 경로]
출력 경로를 주면 거기에 쓴다(없으면 tests/expected/facts.json — 사람이 직접 칠 때만).
"""
import json
import os
import subprocess
import sys
import warnings

warnings.simplefilter('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ['DJANGO_SETTINGS_MODULE'] = 'bakerydemo.settings.dev'


def stop(msg):
    print('멈춤: ' + msg)
    sys.exit(1)


import django  # noqa: E402

django.setup()
import wagtail  # noqa: E402

if wagtail.__version__ != '2.16.3':
    stop('원본(Wagtail 2.16.3)이 아니다: %s' % wagtail.__version__)
dirty = subprocess.run(['git', 'diff', '--quiet', 'legacy-start', '--', 'bakerydemo'], cwd=ROOT).returncode
if dirty:
    stop('bakerydemo/ 코드가 태그 legacy-start와 다르다')

from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402
from django.test.utils import setup_test_environment  # noqa: E402

from tests import helpers  # noqa: E402

OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else helpers.EXPECTED_PATH
if os.path.exists(OUT):
    stop('이미 있다: %s (덮어쓰지 않는다)' % OUT)

setup_test_environment()
runner = DiscoverRunner(verbosity=0, interactive=False)
old = runner.setup_databases()
try:
    helpers.load_example_data()
    c = Client()
    facts = {key: helpers.jsonable(fn(c)) for key, fn in helpers.FACTS.items()}
finally:
    runner.teardown_databases(old)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(facts, f, ensure_ascii=False, indent=1, sort_keys=True)
    f.write('\n')
print('기대값 %d개를 썼다 → %s' % (len(facts), OUT))
