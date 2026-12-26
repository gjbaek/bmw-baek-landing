# -*- coding: utf-8 -*-
"""배포 후 실행. 네이버와 빙에 바뀐 페이지를 알린다: python3 scripts/indexnow.py"""
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re

KEY = '7c1f0a94be2d4f6fa3d85e07c96b12de'
HOST = 'www.bmwgjbaek.com'
urls = re.findall(r'<loc>(.*?)</loc>', (Path(__file__).resolve().parents[1] / 'dist/sitemap.xml').read_text())
data = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls}).encode()
for endpoint in ['https://searchadvisor.naver.com/indexnow', 'https://www.bing.com/indexnow']:
    try:
        with urlopen(Request(endpoint, data, {'Content-Type': 'application/json; charset=utf-8'}), timeout=20) as r:
            print(endpoint, r.status, f'{len(urls)}개 주소 전송')
    except Exception as exc:
        print(endpoint, '실패', exc)
