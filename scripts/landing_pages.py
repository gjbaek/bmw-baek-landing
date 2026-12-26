# -*- coding: utf-8 -*-
"""검색으로 바로 들어오는 두 페이지: 전체 가격표(/price/)와 한남 전시장(/showroom/)."""
from html import escape as e
from site_sections import PRICES, CHECKED, won, short_name

ORIGIN = 'https://www.bmwgjbaek.com'
KAKAO = 'https://open.kakao.com/o/stXSvxki'
MAP = 'https://map.naver.com/p/search/도이치모터스%20BMW%20한남%20전시장'
GROUPS = [
    ('sedan', '세단·쿠페', ['3-series', '5-series', '7-series', '2-gran-coupe', '4-gran-coupe', '8-gran-coupe', '2-coupe', '4-coupe', '4-convertible', 'z4']),
    ('suv', 'SUV', ['x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x7', 'xm']),
    ('ev', '전기차', ['ix1', 'ix2', 'ix3', 'ix', 'i4', 'i5', 'i7']),
    ('hatch', '해치백·투어링·MPV', ['1-series', '2-active-tourer', '3-touring']),
    ('m', 'M', ['m2', 'm3', 'm3-touring', 'm4', 'm4-convertible', 'm5', 'm5-touring', 'x5-m', 'x6-m']),
]
BUDGETS = [('5천만 원대까지', 0, 6000), ('6천만 원대', 6000, 7000), ('7천만 원대', 7000, 8000), ('8천만–9천만 원대', 8000, 10000), ('1억–1억 5천만 원 미만', 10000, 15000), ('1억 5천만 원 이상', 15000, 10**6)]
SHOWROOM_SCHEMA = {'@type': 'AutoDealer', '@id': ORIGIN + '/#showroom', 'name': '도이치모터스 BMW 한남 전시장', 'url': ORIGIN + '/showroom/', 'telephone': '+82-2-749-7301', 'address': {'@type': 'PostalAddress', 'streetAddress': '이태원로 249', 'addressLocality': '용산구', 'addressRegion': '서울특별시', 'addressCountry': 'KR'}, 'openingHoursSpecification': {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], 'opens': '09:00', 'closes': '20:00'}, 'image': ORIGIN + '/assets/og-home.jpg', 'brand': {'@type': 'Brand', 'name': 'BMW'}, 'hasMap': MAP, 'parentOrganization': {'@type': 'Organization', 'name': '도이치모터스', 'url': 'https://www.deutschmotors.com/'}}


def crumbs(name, path):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '홈', 'item': ORIGIN + '/'}, {'@type': 'ListItem', 'position': 2, 'name': name, 'item': ORIGIN + path}]}


def price_page(models):
    by = {m['slug']: m for m in models}
    prices = PRICES['models']
    listed = [s for _, _, slugs in GROUPS for s in slugs]
    assert sorted(listed) == sorted(prices), set(listed) ^ set(prices)
    start = {s: min(r['price'] for r in g[0]['rows']) for s, g in prices.items()}
    total = sum(len(g['rows']) for gs in prices.values() for g in gs)
    budget = ''
    for label, low, high in BUDGETS:
        hits = sorted((s for s in start if low <= start[s] < high), key=start.get)
        budget += f'<li><strong>{label}</strong><p>' + ''.join(f'<a href="#price-{s}">{e(short_name(by[s]).replace("BMW ", ""))}</a>' for s in hits) + '</p></li>'
    sections = ''
    for key, title, slugs in GROUPS:
        blocks = ''
        for s in slugs:
            tables = ''
            for g in prices[s]:
                caption = f'<caption>{e(g["title"])}</caption>' if g['title'] else f'<caption class="sr-only">{e(by[s]["name"])} 트림별 가격</caption>'
                tables += f'<table>{caption}<tbody>' + ''.join(f'<tr><th scope="row">{e(r["trim"])}</th><td>{won(r["price"])}</td></tr>' for r in g['rows']) + '</tbody></table>'
            blocks += f'<article id="price-{s}"><div class="price-model"><h3>{e(by[s]["name"])}</h3><a href="/models/{s}/">사진과 혜택 보기 →</a></div>{tables}</article>'
        sections += f'<section class="price-group" id="{key}"><h2>{title}</h2>{blocks}</section>'
    jump = ''.join(f'<a href="#{key}">{title}</a>' for key, title, _ in GROUPS)
    body = f'''<div class="wrap breadcrumb"><a href="/">홈</a><span>/</span>가격표</div><div class="wrap price-page"><header><h1>{PRICES["period"]}<br>BMW 가격표</h1><p class="lead">BMW 코리아 공식 가격 {total}개 트림을 한 페이지에 모았습니다.<br>모두 부가세를 포함한 금액입니다.</p><p class="source-note">{CHECKED} 확인 · 옵션과 등록비용은 별도이며 예고 없이 바뀔 수 있습니다. <a class="source-link" href="{PRICES["source"]}" target="_blank" rel="noopener noreferrer">BMW 코리아 공식 가격표 ↗<span class="sr-only"> (새 창)</span></a></p></header><section class="price-budget"><h2>예산으로 찾기</h2><p>각 모델의 가장 낮은 트림 가격 기준입니다.</p><ul>{budget}</ul></section><nav class="guide-jump-links" aria-label="차종별 가격표">{jump}</nav>{sections}<p class="source-note">신형 X5 가격은 BMW 코리아의 12월 2일 출시 발표 기준입니다. 이전 7시리즈와 i7 가격은 12월 공식 혜택 안내에 나온 차량가격입니다.</p><section class="landing-contact"><h2>실제 견적은<br>이 가격과 다릅니다</h2><p>옵션과 등록비용이 더해지고, 이번 달 지원금과 재고 조건이 빠집니다. 관심 트림을 알려주시면 최종 금액으로 견적을 드리겠습니다.</p><div><a class="button kakao-button" href="{KAKAO}" target="_blank" rel="noopener noreferrer">카카오톡으로 견적 받기 ↗<span class="sr-only"> (새 창)</span></a><a class="button outline-button" href="/finance/">이번 달 프로모션 보기 →</a></div></section></div>'''
    low = min(start, key=start.get)
    desc = f'{PRICES["period"]} BMW 코리아 공식 가격 {total}개 트림. 1시리즈 {won(start["1-series"])}, 3시리즈 {won(start["3-series"])}, 5시리즈 {won(start["5-series"])}, X3 {won(start["x3"])}, 신형 X5 {won(start["x5"])}부터. 예산별로도 찾을 수 있습니다.'
    schema = {'@context': 'https://schema.org', '@graph': [{'@type': 'WebPage', 'name': f'{PRICES["period"]} BMW 가격표', 'url': ORIGIN + '/price/', 'inLanguage': 'ko-KR', 'dateModified': PRICES['checkedAt'], 'author': {'@type': 'Person', '@id': ORIGIN + '/#advisor', 'name': '백경재'}}, crumbs('BMW 가격표', '/price/')]}
    return f'BMW 가격표 {PRICES["period"]} 전 모델·트림별 | 백경재 대리', desc, '/price/', body, schema


def showroom_page():
    faq = [
        ('한남 전시장은 몇 시까지 하나요?', '매일 오전 9시부터 오후 8시까지 운영합니다. 담당자가 외근이나 출고로 자리를 비울 수 있으니 오시기 전에 연락 주세요.'),
        ('시승은 어떻게 신청하나요?', '원하는 모델과 날짜, 시간을 카카오톡이나 문자로 보내주세요. 시승차가 있는지 확인하고 시간을 잡아드립니다. 당일에는 운전면허증을 가져오셔야 합니다.'),
        ('보고 싶은 차가 전시장에 있나요?', '전시장에는 4대까지 전시할 수 있고 차량이 자주 바뀝니다. 모델을 미리 알려주시면 볼 수 있는 차량이 있는지 알려드리겠습니다.'),
        ('예전 한남대로 전시장과 같은 곳인가요?', '2026년 6월에 이태원로 249로 옮겼습니다. 예전 주소로 가시지 않게 주의해 주세요.'),
    ]
    rows = ''.join(f'<details><summary>{q}<span class="faq-toggle" aria-hidden="true"></span></summary><div class="faq-answer">{a}</div></details>' for q, a in faq)
    sms = 'sms:01083089819?body=%EC%95%88%EB%85%95%ED%95%98%EC%84%B8%EC%9A%94.%20BMW%20%EC%8B%9C%EC%8A%B9%EC%9D%84%20%EC%8B%A0%EC%B2%AD%ED%95%98%EA%B3%A0%20%EC%8B%B6%EC%8A%B5%EB%8B%88%EB%8B%A4.%20%EB%AA%A8%EB%8D%B8%3A%20%2F%20%EB%82%A0%EC%A7%9C%3A%20%2F%20%EC%8B%9C%EA%B0%84%3A%20'
    body = f'''<div class="wrap breadcrumb"><a href="/">홈</a><span>/</span>한남 전시장</div><div class="wrap showroom-page"><header><h1>BMW 한남 전시장<br>위치와 시승 신청</h1><p class="lead">도이치모터스가 운영하는 BMW 공식 전시장입니다.<br>2026년 6월 이태원로로 옮겨 새로 문을 열었습니다.</p></header><dl class="showroom-facts"><div><dt>주소</dt><dd>서울특별시 용산구 이태원로 249<a class="source-link" href="{MAP}" target="_blank" rel="noopener noreferrer">네이버 지도 ↗<span class="sr-only"> (새 창)</span></a></dd></div><div><dt>운영시간</dt><dd>매일 09:00–20:00<small>2026년 10월 도이치모터스 안내 기준</small></dd></div><div><dt>지하철</dt><dd>6호선 한강진역·이태원역 인근</dd></div><div><dt>담당자</dt><dd>백경재 대리 <a href="tel:01083089819">010-8308-9819</a></dd></div><div><dt>전시장 전화</dt><dd><a href="tel:027497301">02-749-7301</a></dd></div><div><dt>전시 공간</dt><dd>지상 1층–지하 2층, 차량 4대 전시<small>지하 1층에 신차 인도 공간이 따로 있습니다</small></dd></div></dl><section class="showroom-drive"><h2>시승 신청</h2><p>아래 세 가지를 보내주시면 시승차를 확인하고 시간을 잡아드립니다.</p><ol><li><strong>모델</strong><span>비교 중인 차가 있으면 같이 적어주세요</span></li><li><strong>날짜와 시간</strong><span>가능한 시간을 두세 개 적어주시면 맞추기 쉽습니다</span></li><li><strong>함께 오실 분</strong><span>뒷좌석에 탈 가족이 있다면 같이 오시는 게 좋습니다</span></li></ol><div><a class="button kakao-button" href="{KAKAO}" target="_blank" rel="noopener noreferrer">카카오톡으로 시승 신청 ↗<span class="sr-only"> (새 창)</span></a><a class="button outline-button" href="{sms}">문자로 신청</a></div></section><section class="advisor-faq"><h2>방문 전 자주 묻는 질문</h2><div class="faq-list">{rows}</div></section><section class="landing-contact"><h2>오시기 전에<br>가격부터 보세요</h2><p>관심 모델의 가격과 이번 달 지원금을 알고 오시면 상담 시간을 견적 비교에 쓸 수 있습니다.</p><div><a class="button outline-button" href="/price/">BMW 전체 가격표 →</a><a class="button outline-button" href="/finance/">이번 달 프로모션 →</a></div></section></div>'''
    schema = {'@context': 'https://schema.org', '@graph': [SHOWROOM_SCHEMA, {'@type': 'WebPage', 'name': 'BMW 한남 전시장 위치와 시승 신청', 'url': ORIGIN + '/showroom/', 'inLanguage': 'ko-KR', 'about': {'@id': ORIGIN + '/#showroom'}}, crumbs('BMW 한남 전시장', '/showroom/')]}
    return 'BMW 한남 전시장 위치·운영시간·시승 신청 | 도이치모터스 백경재', 'BMW 한남 전시장은 서울 용산구 이태원로 249, 한강진역·이태원역 인근에 있습니다. 매일 9시–20시 운영. 시승 신청과 신차 견적은 도이치모터스 백경재 대리 010-8308-9819.', '/showroom/', body, schema
