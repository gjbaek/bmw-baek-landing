# -*- coding: utf-8 -*-
"""Generate static model/finance pages. No runtime API or Vercel build required."""
from pathlib import Path
from html import escape as e
from urllib.parse import quote
from site_sections import header, lineup_hub, category_pages, finance_body, home_sections, comment_block, price_section, price_from, model_video, upcoming_section, CHECKED, PRICES, fill, short_name, won, support_text
from advisor_content import GUIDE_PATH, buying_guide, model_faq, color_section, edition_cards, consultation, FAQ
from landing_pages import price_page, showroom_page, SHOWROOM_SCHEMA
from new_model_preview import PREVIEW_PATH, ASSETS, PRESS_SOURCE, home_hero, preview_body, model_preview_link
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
ORIGIN = 'https://www.bmwgjbaek.com'
MODELS = json.loads((ROOT / 'data/models.json').read_text())
FINANCE = json.loads((ROOT / 'data/finance.json').read_text())
for m in MODELS:
    m['description'] = fill(m['description'])
BY_SLUG = {m['slug']: m for m in MODELS}
VERIFY = json.loads((ROOT / 'data/site-verification.json').read_text())
VERIFY_TAGS = ''.join(f'<meta name="{k}-site-verification" content="{e(VERIFY[k])}">' for k in ['naver', 'google'] if VERIFY[k])
KAKAO = 'https://open.kakao.com/o/stXSvxki'
YEAR, MONTH = FINANCE['validFrom'][:7].split('-')
PERIOD = f'{YEAR}년 {int(MONTH)}월'
DATE_RANGE = FINANCE['validFrom'].replace('-', '.') + '–' + FINANCE['validThrough'].replace('-', '.')
CHECK_DATE = FINANCE['checkedAt'].replace('-', '.')

CATEGORIES = ['전체', '컴팩트', '세단', 'SUV', '전기차', '투어링', '쿠페', 'M']


def safe_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def external(url, text, css='source-link'):
    return f'<a class="{css}" href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(text)} <span aria-hidden="true">↗</span><span class="sr-only"> (새 창)</span></a>'


def footer():
    return f'''<footer class="catalog-footer wrap"><a class="footer-wordmark" href="/">BMW · 백경재 대리</a><p>도이치모터스 한남 전시장 · 서울특별시 용산구 이태원로 249<br><a href="tel:01083089819">010-8308-9819</a></p><p>백경재 대리의 개인 상담 사이트이며 BMW Korea·도이치모터스 기업 공식 홈페이지와 별도로 운영됩니다.<br>차량 이미지 © BMW AG. 이미지는 국내 판매 사양과 다를 수 있습니다.</p><nav class="footer-links" aria-label="바로가기"><a href="/price/">BMW 가격표</a><a href="/finance/">{int(MONTH)}월 프로모션</a><a href="/showroom/">한남 전시장·시승</a><a href="/guides/bmw-selection/">구매 가이드</a></nav><div><a href="/privacy.html">개인정보·이용 안내</a> {external('https://www.bmw.co.kr/ko/all-models.html', 'BMW 공식 모델 정보')}</div></footer>'''


def contact(model='BMW'):
    sms = 'sms:01083089819?body=' + quote(f'안녕하세요. {model} 모델과 구매 조건을 상담받고 싶습니다.')
    return f'''<div class="detail-contact"><div><strong>{e(model)} 상담</strong><span>관심 트림과 구매 예정 시기를 알려주세요.</span></div><div>{external(KAKAO, '카카오톡 상담', 'button kakao-button')}<a class="button outline-button" data-model-sms="{e(model)}" href="{sms}">문자로 문의</a></div></div>'''


def document(title, description, path, body, schema=None, image='/assets/og-home.jpg'):
    schema = schema or {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': ORIGIN + path, 'inLanguage': 'ko-KR'}
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{ORIGIN}{path}"><link rel="icon" href="/assets/bmw-logo.webp"><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/catalog.css"><meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{ORIGIN}{path}"><meta property="og:image" content="{ORIGIN}{image}"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="BMW 백경재 · 도이치모터스 한남 전시장"><meta name="twitter:card" content="summary_large_image">{VERIFY_TAGS}<script src="/catalog.js" defer></script><script type="application/ld+json">{safe_json(schema)}</script></head><body class="catalog-page">{header()}<main id="main">{body}</main>{footer()}</body></html>'''


def write_page(path, html):
    target = DIST / path.strip('/') / 'index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html)


def status_badge(m):
    status = m.get('status')
    return f'<span class="car-status{" soon" if status == "출시 예정" else ""}">{status}</span>' if status else ''


def card(m):
    v = m['variants'][0]
    names = ' '.join(v['name'] for v in m['variants'] + m.get('additionalVariants', []))
    return f'''<article class="car-card" data-category="{m['category']}" data-search="{e(m['name'] + ' ' + names)}"><a href="/models/{m['slug']}/"><div class="car-card-heading"><span class="car-category">{m['category']}</span>{status_badge(m)}</div><h3>{e(m['name'].replace('BMW ', ''))}</h3><div class="car-card-photo"><img src="{v['image']}" width="1128" height="921" alt="{e(v['name'])} 외관" loading="lazy" decoding="async"></div><p>{e(m['tagline'])}</p><p class="car-price">{price_from(m["slug"]) or ("국내 가격 미정" if m["slug"] == "i3" else "가격 문의")}</p><span class="car-card-link">모델 보기 <span aria-hidden="true">↗</span></span></a></article>'''


def catalog():
    filters = ''.join(f'<button type="button" data-filter="{c}" aria-pressed="{str(i == 0).lower()}">{c}</button>' for i, c in enumerate(CATEGORIES))
    body = f'''<section class="catalog-intro wrap"><p class="kicker">백경재 대리의 모델 안내</p><h1>BMW 전체 모델</h1><p class="lead">1시리즈부터 액티브 투어러, 투어링, BMW M까지.<br>모델을 누르면 사진과 트림별 가격을 볼 수 있습니다.</p></section><section class="wrap catalog-list" aria-labelledby="catalog-heading"><div class="catalog-toolbar"><h2 id="catalog-heading">BMW 모델 목록</h2><label class="model-search"><span class="sr-only">모델 검색</span><input type="search" id="model-search" placeholder="모델명 검색 · 예: 액티브 투어러" autocomplete="off"></label></div><div class="catalog-filters" aria-label="차체별 필터">{filters}</div><p class="result-count" id="result-count" role="status">{len(MODELS)}개 모델 · 파생 구성은 상세 페이지에서 확인</p><div class="catalog-grid">{''.join(card(m) for m in MODELS)}</div><div class="catalog-empty" hidden><p>검색한 모델을 찾지 못했어요.</p><button type="button" id="reset-catalog">전체 모델 보기</button></div><p class="source-note">{CHECKED} BMW 코리아 공식 라인업과 {PRICES["period"]} 가격표 기준. 사진은 대표 구성으로, 국내 판매·시승 가능 여부와 정확한 사양은 상담 시 확인합니다. {external('https://www.bmw.co.kr/ko/all-models.html','공식 라인업 확인')}</p></section>{upcoming_section()}<section class="wrap catalog-finance-link"><div><p class="kicker">구매 혜택</p><h2>{PERIOD}<br>할부·리스 혜택</h2><p>모델별 지원금과 적용 조건을 확인하세요.</p></div><a href="/finance/" class="button primary">구매 혜택 보기 ↗</a></section>'''
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'BMW 모델별 안내', 'url': ORIGIN + '/models/all/', 'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': ORIGIN + '/models/' + m['slug'] + '/', 'name': m['name']} for i, m in enumerate(MODELS)]}}
    write_page('/models/all/', document(f'BMW 전체 모델 {len(MODELS)}종 사진·가격 | 한남 전시장 백경재', f'1시리즈부터 X7, 전기차 i 시리즈와 M까지 BMW {len(MODELS)}개 모델의 사진과 {PERIOD} 공식 가격. 출시 예정인 신형 3시리즈와 i3, iX4도 볼 수 있습니다.', '/models/all/', body, schema))


CHECKS = {
    '컴팩트': [('주차', '자주 가는 주차장에서 문을 얼마나 열 수 있는지 떠올려 보세요.'), ('뒷좌석', '뒤에 탈 사람이 있다면 시승 때 함께 오세요.'), ('차체 형태', '해치백, 그란 쿠페, 액티브 투어러는 트렁크 여는 방식부터 다릅니다.')],
    '세단': [('승차감', '과속방지턱이 있는 길을 천천히 지나가 보세요.'), ('뒷좌석', '가족이 탈 차라면 뒷자리에도 앉아보세요.'), ('옵션', '주차 보조와 통풍시트처럼 매일 쓰는 기능부터 고르세요.')],
    'SUV': [('카시트', '쓰시는 카시트가 있다면 시승 때 가져와 끼워보세요.'), ('짐', '유모차나 골프백은 직접 실어보는 게 가장 정확합니다.'), ('시야', '골목과 지하주차장에서 차폭이 부담스럽지 않은지 보세요.')],
    '전기차': [('충전', '집이나 회사에 충전기가 있으면 전기차의 장점이 커집니다.'), ('장거리', '자주 가는 먼 곳까지의 거리를 알려주시면 충전 계획을 같이 짚어드립니다.'), ('견적', '보조금과 지원금이 이미 반영된 금액인지 구분해서 비교하세요.')],
    '투어링': [('짐', '유모차나 캠핑 장비를 가져와 실어보세요.'), ('뒷좌석', '좌석을 접지 않고도 짐이 다 들어가는지가 중요합니다.'), ('세단과 비교', '같은 길을 세단으로도 달려보면 차이를 알기 쉽습니다.')],
    '쿠페': [('뒷좌석', '뒤에 사람을 태울 일이 한 달에 몇 번인지 세어보세요.'), ('문 길이', '2도어는 문이 깁니다. 좁은 주차장에서 내려보세요.'), ('승차감', '출퇴근길처럼 막히는 구간도 시승에 넣어보세요.')],
    'M': [('승차감', '컴포트와 스포츠 모드를 모두 켜고 달려보세요.'), ('비교', 'M 퍼포먼스 모델과 번갈아 타면 가격 차이가 납득되는지 알 수 있습니다.'), ('유지비', '타이어와 보험료까지 넣어 예산을 잡으세요.')]
}


def compact_comparison(slug):
    if slug not in {'1-series', '2-active-tourer', '2-gran-coupe'}:
        return ''
    choices = [
        ('1-series', '1시리즈', '5도어 해치백', '도심 주행용 해치백을 찾을 때', '주차 공간 · 뒷좌석 승하차'),
        ('2-active-tourer', '액티브 투어러', '실내·적재 활용 중심', '동승자와 짐을 함께 싣는 일이 잦을 때', '카시트 설치 · 유모차 적재'),
        ('2-gran-coupe', '2시리즈 그란 쿠페', '4도어 쿠페 스타일', '뒷문을 유지하면서 쿠페 형태를 원할 때', '뒷좌석 머리 공간 · 승하차')
    ]
    rows = ''.join(f'<tr><th scope="row"><a href="/models/{key}/">{name} ↗</a></th><td>{body}</td><td>{usage}</td><td>{test}</td></tr>' for key, name, body, usage, test in choices)
    return '<section class="compact-comparison"><h2>1시리즈·액티브 투어러·그란 쿠페 비교</h2><p>뒷좌석과 짐 공간, 타고 내리는 방식을 비교하세요.</p><div class="comparison-scroll" role="region" aria-label="컴팩트 모델 비교표" tabindex="0"><table><thead><tr><th scope="col">모델</th><th scope="col">차체의 성격</th><th scope="col">고려할 상황</th><th scope="col">시승에서 확인</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>'


def benefit_text(b):
    return ', '.join(f"{i['label']} 월 최대 {i['monthlyMax']}만 원씩 {i['months']}개월(총 최대 {i['totalMax']:,}만 원)" for i in b['items'])


def price_rows(slug, groups):
    """신형과 이전 모델이 섞인 모델은 신형만, 나머지는 전체 트림을 낮은 가격순으로."""
    use = groups[:1] if slug in ('x5', '7-series', 'i7') else groups
    return sorted((r for g in use for r in g['rows']), key=lambda r: r['price'])


def price_questions(m):
    """검색에서 가장 많이 묻는 가격·프로모션 질문. 숫자는 prices.json과 finance.json에서만 가져온다."""
    slug, name, out = m['slug'], short_name(m), []
    groups = PRICES['models'].get(slug)
    if groups:
        rows = price_rows(slug, groups)
        lead = f'{PERIOD} BMW 코리아 공식 가격으로 '
        if len(groups) > 1 and slug in ('x5', '7-series', 'i7'):
            lead += '신형은 '
        text = f'{lead}{rows[0]["trim"]}이(가) {won(rows[0]["price"])}입니다.' if len(rows) == 1 else f'{lead}{rows[0]["trim"]} {won(rows[0]["price"])}부터 {rows[-1]["trim"]} {won(rows[-1]["price"])}까지입니다.'
        out.append((f'{name} 가격은 얼마인가요?', text.replace('이(가)', '') + ' 부가세를 포함한 금액이고 옵션과 등록비용은 별도입니다.'))
    found = [b for b in FINANCE['benefits'] if slug in b['slugs']]
    if found:
        parts = []
        for b in found:
            head = f'{b["name"]}: ' if len(found) > 1 or len(b['slugs']) > 1 else ''
            parts.append(head + (benefit_text(b) + ' 지원이 있습니다.' if b['items'] else '. '.join(b['points'][:2]) + '.'))
        tail = ' 신형 X5에 적용되는 조건은 상담 때 따로 안내해 드립니다.' if slug == 'x5' else ' BMW 파이낸셜 서비스 상품을 이용할 때의 조건입니다.'
        out.append((f'{int(MONTH)}월 {name} 프로모션은 어떤 게 있나요?', ' '.join(parts) + tail))
    return out


def model_meta(m):
    slug, name = m['slug'], short_name(m)
    groups = PRICES['models'].get(slug)
    benefit = [b for b in FINANCE['benefits'] if slug in b['slugs']]
    special = {
        'x5': '신형 BMW X5 가격·풀체인지 정보',
        '7-series': f'신형 BMW 7시리즈 가격·{int(MONTH)}월 프로모션',
        '3-series': f'BMW 3시리즈 가격·{int(MONTH)}월 프로모션',
        '5-series': f'BMW 5시리즈 가격·{int(MONTH)}월 프로모션 (520i·530i)',
        'ix3': '신형 BMW iX3 가격·보조금·주행거리',
        'i3': 'BMW i3 전기 세단 국내 출시·사진',
    }
    title = special.get(slug) or (f'{name} 가격·{int(MONTH)}월 프로모션' if groups and benefit else f'{name} 가격표 ({PERIOD})' if groups else f'{name} 구매 상담')
    if groups:
        rows = price_rows(slug, groups)
        span = won(rows[0]['price']) if len(rows) == 1 else f'{won(rows[0]["price"])}부터 {won(rows[-1]["price"])}까지'
        desc = f'{PERIOD} {"신형 " if len(groups) > 1 and slug != "5-series" else ""}{name} 공식 가격은 {span}.'
        items = [i for b in benefit for i in b['items']]
        if slug == 'x5':
            desc += ' 이전 세대 X5와 구분하는 법, 두 세대 가격 비교까지 정리했습니다.'
        elif items:
            desc += f' {int(MONTH)}월 리스·할부 지원은 총 최대 {max(i["totalMax"] for i in items):,}만 원.'
        elif slug == 'ix3':
            desc += ' 1회 충전 최대 611km, 전기차 보조금과 12월 혜택까지 정리했습니다.'
        else:
            desc += ' 트림별 가격과 사진을 한 페이지에 정리했습니다.'
    else:
        desc = {'8-coupe': f'BMW 8시리즈 쿠페는 {PERIOD} 공식 가격표에 없는 모델입니다. 남은 차량과 8시리즈 그란 쿠페를 함께 알아봐 드립니다.', 'i3': 'BMW 전기 세단 i3의 외관과 실내 사진. 국내 출시 예정이며 출시일과 가격은 아직 나오지 않았습니다.'}[slug]
    return title + ' | 한남 전시장 백경재', desc + ' 견적·시승 상담은 도이치모터스 BMW 한남 전시장 백경재 대리.'


def model_page(m):
    slug, name = m['slug'], m['name']
    heading = e(name)
    for ending in ['액티브 투어러', '그란 쿠페', '컨버터블', '투어링', '세단', '로드스터', '쿠페']:
        if name.endswith(' ' + ending):
            heading = '<span class="model-title-part">' + e(name[:-len(ending)].strip()) + '</span> <span class="model-title-part">' + e(ending) + '</span>'
            break
    v = m['variants'][0]
    options = ''.join(f'<option value="{i}">{e(x["name"])}</option>' for i, x in enumerate(m['variants']))
    variant_rows = ''.join(f'<li><div><strong>{e(x["name"])}</strong><span>{x["fuel"]}</span></div>{external(x["source"], "공식 정보")}</li>' for x in m['variants'])
    for item in m.get('additionalVariants', []):
        variant_rows += f'<li><div><strong>{e(item["name"])}</strong><span>{e(item["fuel"])} · {e(item["note"])}</span><p class="source-note">{e(item["sourcePeriod"])} · 확인 {e(item["checkedAt"])}</p></div>{external(item["source"], "공식 정보")}</li>'
    if slug == '5-series':
        variant_rows += '<li><div><strong>BMW 520i</strong><span>가솔린 · 12월 공식 가격표 등재 트림</span></div>' + external(PRICES['source'], '공식 정보') + '</li>'
    checks = ''.join(f'<article><span>0{i + 1}</span><h3>{title}</h3><p>{text}</p></article>' for i, (title, text) in enumerate(CHECKS[m['category']]))
    related = [x for x in MODELS if x['category'] == m['category'] and x['slug'] != slug][:3]
    # Editorial comparisons for the otherwise single-member Touring category.
    if slug == '3-touring':
        related = [BY_SLUG[x] for x in ['3-series', '2-active-tourer', 'x3']]
    if slug == '2-active-tourer':
        related = [BY_SLUG[x] for x in ['1-series', '2-gran-coupe', 'x1']]
    specs = ''
    if slug == '1-series':
        specs = '<div class="verified-specs"><div><strong>5<span>도어</span></strong><p>뒷문이 있는 해치백</p></div><div><strong>204<span>마력</span></strong><p>120 최고 출력</p></div><div><strong>12.0<span>km/L</span></strong><p>120 복합연비 · 3등급</p></div></div><p class="source-note">BMW 120 공식 제원 기준. 복합 CO₂ 배출량 140g/km. 연비와 성능은 운전·적재·도로 조건 등에 따라 달라집니다.</p>'
    if slug == '2-active-tourer':
        specs = '<div class="verified-specs"><div><strong>470–1,455<span>L</span></strong><p>트렁크 용량 · 공식 안내</p></div><div><strong>204<span>마력</span></strong><p>220i 최고 출력</p></div><div><strong>11.9<span>km/L</span></strong><p>220i 복합연비 · 3등급</p></div></div><p class="source-note">220i 공식 제원 기준. 복합 CO₂ 배출량 140g/km. 연비와 성능은 운전·적재·도로 조건 등에 따라 달라집니다.</p>'
    SPECS = {
        'x5': ([('400', '마력', '40 xDrive 최고 출력'), ('655–1,850', 'L', '트렁크 용량'), ('10.3', 'km/L', '40 xDrive 복합연비 · 4등급')], '신형 X5 40 xDrive 공식 제원 기준. 복합 CO₂ 배출량 162g/km. 연비와 성능은 운전·적재·도로 조건 등에 따라 달라집니다.'),
        '7-series': ([('400', '마력', '740 xDrive 최고 출력'), ('5,395', 'mm', '차체 길이'), ('11.0', 'km/L', '740 xDrive 복합연비 · 4등급')], '740 xDrive 공식 제원 기준. 복합 CO₂ 배출량 152g/km. 연비와 성능은 운전·적재·도로 조건 등에 따라 달라집니다.'),
        'i7': ([('508', 'km', 'i7 60 xDrive 1회 충전 주행거리'), ('4.0', 'km/kWh', '복합전비 · 4등급'), ('4.8', '초', '시속 100km 가속')], 'i7 60 xDrive 공식 제원 기준. 주행거리와 전비는 온도·운전·적재 조건 등에 따라 달라집니다.'),
        'ix3': ([('588–611', 'km', '1회 충전 주행거리'), ('4.8–4.9', 'km/kWh', '복합전비 · 3등급'), ('469', '마력', '최고 출력')], 'iX3 50 xDrive 국내 인증 제원 기준. 트림과 선택 사양에 따라 다르며, 주행거리는 온도·운전·적재 조건 등에 따라 달라집니다.'),
    }
    if slug in SPECS:
        cells, note = SPECS[slug]
        specs = '<div class="verified-specs">' + ''.join(f'<div><strong>{a}<span>{b}</span></strong><p>{c}</p></div>' for a, b, c in cells) + f'</div><p class="source-note">{note}</p>'
    benefit = next((o for o in FINANCE['benefits'] if slug in o['slugs']), None)
    finance = '<p class="kicker">구매 혜택</p><h2>'+PERIOD+' 혜택</h2><p>'+('공식 혜택 안내는 이전 세대 X5 기준입니다. 신형 X5의 조건은 상담 시 확인해 드리겠습니다.' if slug == 'x5' else '구매 방식에 따라 받을 수 있는 지원이 달라집니다.')+'</p><a class="button outline-button" href="/finance/#benefit-'+benefit.get('id', benefit['modelSlug'])+'">이 모델의 구매 혜택 보기 →</a>' if benefit else '<p class="kicker">구매 상담</p><h2>할부·리스 조건이 궁금하신가요?</h2><p>관심 트림과 구매 시기를 보내주시면 견적과 적용 조건을 확인해 드리겠습니다.</p>'
    body = f'''<div class="wrap breadcrumb"><a href="/">홈</a><span>/</span><a href="/models/">모델 보기</a><span>/</span>{e(name)}</div><section class="model-detail wrap" data-model-detail><div class="model-detail-top"><div><p class="kicker">백경재 대리의 모델 안내 · {m['category']}</p><h1>{heading}</h1><p class="detail-tagline">{e(m['tagline'])}</p></div><a href="/models/" class="text-link">다른 모델 보기 ↗</a></div><div class="model-stage"><span class="stage-word" aria-hidden="true">{e(name.replace('BMW ', '').split(' ')[0])}</span><img id="detail-image" src="{v['image']}" width="1128" height="921" alt="{e(v['name'])} 전면 사선" fetchpriority="high"><div class="angle-switch" aria-label="사진 방향"><button type="button" data-angle="front" aria-pressed="true">전면 사선</button><button type="button" data-angle="side" aria-pressed="false">측면</button></div></div><div class="model-selector-row"><label>사진으로 살펴볼 구성<select id="variant-select">{options}</select></label><p><span id="variant-fuel">{v['fuel']}</span><br><span class="muted">{m['availability']}</span></p></div><p class="source-note">사진은 구성별 대표 이미지입니다. 색상·옵션은 실제 판매 차량과 다를 수 있습니다.</p>{comment_block(m)}{specs}<div class="model-story"><h2>{e(short_name(m))}, 어떤 차인가요?</h2><p>{e(m['description'])}</p></div>{price_section(slug, short_name(m))}{model_video(slug)}{compact_comparison(slug)}{color_section(m)}{edition_cards(slug)}<div class="variant-list"><h2>트림별 구성</h2><p>BMW 공식 모델 안내와 가격표 기준입니다. 현재 판매 여부와 적용 옵션은 문의 후 확인합니다.</p><ul>{variant_rows}</ul></div><section class="check-section"><h2>시승할 때 확인할 점</h2><div class="check-grid">{checks}</div></section><section class="model-finance">{finance}</section>{model_faq(m, price_questions(m))}{consultation(m)}<p class="source-note">공식 정보 확인: {CHECKED} · {external(v['source'], 'BMW Korea 모델 안내')}</p><section class="related-models"><h2>비교할 다른 모델</h2><div class="catalog-grid related-grid">{''.join(card(x) for x in related)}</div></section></section><script type="application/json" id="model-data">{safe_json({'variants': [{k: v for k, v in variant.items() if not k.endswith('Source')} for variant in m['variants']]})}</script>'''
    if slug in {'3-series', 'i3'}:
        body = body.replace('<div class="model-stage">', model_preview_link() + '<div class="model-stage">', 1)
    path = f'/models/{slug}/'
    schema = {'@context': 'https://schema.org', '@graph': [{'@type': 'WebPage', 'name': name + ' 모델·구매 상담 안내', 'url': ORIGIN + path, 'inLanguage': 'ko-KR', 'description': m['description'], 'about': {'@type': 'Car', 'name': name, 'brand': {'@type': 'Brand', 'name': 'BMW'}, 'image': ORIGIN + v['image']}, 'author': {'@type': 'Person', '@id': ORIGIN + '/#advisor', 'name': '백경재'}}, {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '홈', 'item': ORIGIN + '/'}, {'@type': 'ListItem', 'position': 2, 'name': '모델 안내', 'item': ORIGIN + '/models/'}, {'@type': 'ListItem', 'position': 3, 'name': name, 'item': ORIGIN + path}]}]}
    write_page(path, document(*model_meta(m), path, body, schema, v['image']))


def finance_page():
    write_page('/finance/', document(f'BMW {int(MONTH)}월 프로모션 ({YEAR}) 차종별 할부·리스 지원금 | 백경재', f'{PERIOD} BMW 프로모션을 차종별 표로 정리했습니다. {support_text(FINANCE)} 이자율과 재구매 혜택, 풀케어 조건까지 BMW 공식 안내 기준.', '/finance/', finance_body(FINANCE, MODELS)))


def homepage():
    p = DIST / 'index.html'
    html = p.read_text()
    section = home_sections(MODELS, FINANCE)
    if '<!-- catalog-home:start -->' in html:
        html = re.sub(r'<!-- catalog-home:start -->[\s\S]*?<!-- catalog-home:end -->', lambda _: section, html)
    else:
        html, n = re.subn(r'<section class="models section wrap"[\s\S]*?</section>', lambda _: section, html, count=1)
        assert n == 1, 'Home model section not found'
    if '/catalog.css' not in html:
        html = html.replace('<link rel="stylesheet" href="/styles.css">', '<link rel="stylesheet" href="/styles.css">\n<link rel="stylesheet" href="/catalog.css">')
    if '/catalog.js' not in html:
        html = html.replace('<script src="/app.js" defer></script>', '<script src="/app.js" defer></script>\n<script src="/catalog.js" defer></script>')
    html = re.sub(r'<a class="skip"[^>]*>.*?</a>\s*<header[\s\S]*?</header>(?:<aside class="personal-site-notice">[\s\S]*?</aside>)?', lambda _: header(), html, count=1)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    soup.select_one('#hero').replace_with(BeautifulSoup(home_hero(), 'html.parser'))
    for item in soup.select('#faq [data-advisor-faq]'):
        item.decompose()
    target = soup.select_one('#faq .faq-list')
    for key in ['x5-generation', 'wait-3', 'model-year', 'availability', 'colors']:
        item = FAQ[key]
        row = BeautifulSoup(f'<details data-advisor-faq="{key}"><summary>{e(item["question"])}<span class="faq-toggle" aria-hidden="true"></span></summary><div class="faq-answer">{e(item["answer"])}</div></details>', 'html.parser')
        target.append(row)
    more = soup.select_one('#faq .guide-more-link')
    if more:
        target.append(more.extract())
    else:
        target.append(BeautifulSoup(f'<p class="guide-more-link"><a href="{GUIDE_PATH}#guide-questions">좌석·에디션·구매 방식도 더 알아보기 →</a></p>', 'html.parser'))
    # 홈의 고정 문구. 디자인은 그대로 두고 글자만 관리한다.
    strip = soup.select_one('.intro-strip .wrap div')
    strip.clear()
    for text in ['한남 전시장 매일 9시–20시', 'BMW Korea 인증 영업직원', '유튜브 BMW는 끼쟁이 운영']:
        strip.append(BeautifulSoup(f'<span>{text}</span>', 'html.parser'))
    small = soup.select('.social-links small')
    small[1].string, small[2].string = '출고기와 모델별 제원', '최근 영상 보기'
    soup.select_one('.advisor-description').replace_with(BeautifulSoup('<p class="advisor-description">유튜브를 보고 연락 주신 고객님을 만나러 <a href="https://www.youtube.com/watch?v=cSf0zSl0C1k" target="_blank" rel="noopener noreferrer">통영까지 찾아간 적<span class="sr-only"> (새 창)</span></a>도 있습니다.<br>견적부터 시승, 출고까지 직접 챙기겠습니다.</p>', 'html.parser'))
    cred = soup.select_one('.credentials')
    cred.clear()
    for text in ['BMW Korea 인증 영업직원', 'MBC 〈전지적 참견 시점〉 등 방송 출연']:
        cred.append(BeautifulSoup(f'<span>{text}</span>', 'html.parser'))
    soup.select_one('#consult-dialog .eyebrow').string = '구매·시승 상담'
    room = soup.select_one('#showroom')
    for old in room.select('.showroom-more,[data-hours]'):
        old.decompose()
    room.select_one('dl div').insert_after(BeautifulSoup('<div data-hours=""><dt>운영시간</dt><dd>매일 09:00–20:00</dd></div>', 'html.parser'))
    room.select_one('.showroom-title').append(BeautifulSoup('<p class="showroom-more"><a href="/showroom/">운영시간·오시는 길·시승 신청 방법 →</a></p>', 'html.parser'))
    if not soup.select_one('.footer .footer-links'):
        soup.select_one('.footer-channel-links').insert_before(BeautifulSoup('<nav class="footer-links" aria-label="바로가기"><a href="/price/">BMW 가격표</a><a href="/finance/">프로모션</a><a href="/showroom/">한남 전시장·시승</a><a href="/guides/bmw-selection/">구매 가이드</a></nav>', 'html.parser'))
    soup.title.string = f'BMW 한남 전시장 백경재 대리 | 신차 견적·시승·{int(MONTH)}월 프로모션'
    metas = {'description': f'도이치모터스 BMW 한남 전시장 백경재 대리의 상담 사이트. 신형 X5·7시리즈 가격, {PERIOD} 프로모션, 시승 신청을 안내합니다. 서울 용산구 이태원로 249 · 010-8308-9819', 'twitter:card': 'summary_large_image', 'twitter:title': 'BMW 한남 전시장 백경재 대리', 'twitter:description': f'신형 X5·7시리즈 가격과 {int(MONTH)}월 프로모션, 시승 신청.', 'twitter:image': ORIGIN + '/assets/og-home.jpg', 'twitter:image:alt': 'BMW 한남 전시장 백경재 대리'}
    for key, value in metas.items():
        soup.select_one(f'meta[name="{key}"]')['content'] = value
    og = {'og:title': 'BMW 한남 전시장 백경재 대리', 'og:description': metas['twitter:description'], 'og:image': ORIGIN + '/assets/og-home.jpg', 'og:image:width': '1200', 'og:image:height': '630', 'og:image:alt': 'BMW 한남 전시장 백경재 대리'}
    for key, value in og.items():
        soup.select_one(f'meta[property="{key}"]')['content'] = value
    for old in soup.select('meta[name$="site-verification"]'):
        old.decompose()
    if VERIFY_TAGS:
        soup.head.append(BeautifulSoup(VERIFY_TAGS, 'html.parser'))
    profile = soup.select_one('.advisor-copy blockquote')
    if profile:
        profile.clear()
        profile.append('“고객의 입장을 먼저 생각합니다.”')
    html = str(soup)
    html = html.replace('<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>', '')
    p.write_text(html)


def privacy_header():
    p = DIST / 'privacy.html'
    html = p.read_text()
    if '/catalog.css' not in html:
        html = html.replace('</head>', '<link rel="stylesheet" href="/catalog.css"></head>')
    html = re.sub(r'(?:<a class="skip"[^>]*>.*?</a>\s*)?<header[\s\S]*?</header>(?:<aside class="personal-site-notice">[\s\S]*?</aside>)?', lambda _: header(), html, count=1)
    p.write_text(html)


if __name__ == '__main__':
    catalog()
    write_page('/models/', document('BMW 라인업 · 세단·SUV·해치백 | 백경재 대리', f'BMW 세단, SUV, 해치백을 차종별로 나눠 사진과 {PERIOD} 공식 가격을 정리했습니다. 신형 X5와 7시리즈, iX3 포함.', '/models/', lineup_hub(MODELS)))
    category_pages(MODELS, card, write_page, document)
    for model in MODELS:
        model_page(model)
    finance_page()
    write_page('/price/', document(*price_page(MODELS)))
    write_page('/showroom/', document(*showroom_page()))
    write_page(PREVIEW_PATH, document('BMW 3시리즈 풀체인지 사진·국내 출시 소식 | 백경재 대리', '완전변경된 신형 BMW 3시리즈와 전기차 i3의 외관·실내 사진 10장. 국내에는 출시 예정이고 가격은 아직 나오지 않았습니다. 새 소식이 나오면 이 페이지에 올립니다.', PREVIEW_PATH, preview_body(), {'@context':'https://schema.org','@type':'Article','headline':'신형 BMW 3시리즈와 i3 사진 미리보기','datePublished':'2026-09-30','dateModified':'2026-12-26','inLanguage':'ko-KR','author':{'@type':'Person','name':'백경재','url':ORIGIN+'/#advisor'},'image':ORIGIN+ASSETS+'duo-1600.webp','mainEntityOfPage':ORIGIN+PREVIEW_PATH,'citation':PRESS_SOURCE}, ASSETS+'duo-1600.webp'))
    write_page(GUIDE_PATH, document('BMW 구매 가이드 · 모델 비교와 견적 전 체크 | 백경재 대리', '5시리즈와 i5, X1과 X2, X7 6인승과 7인승처럼 헷갈리는 BMW 모델 고르는 기준. 신형 X5 구분법과 색상별 출고 차이, 12월 한정 에디션까지 정리했습니다.', GUIDE_PATH, buying_guide(MODELS), {'@context':'https://schema.org','@type':'Article','headline':'BMW 구매 가이드','inLanguage':'ko-KR','url':ORIGIN+GUIDE_PATH,'dateModified':'2026-12-26','author':{'@type':'Person','name':'백경재','url':ORIGIN+'/#advisor'},'mainEntityOfPage':ORIGIN+GUIDE_PATH}))
    homepage()
    privacy_header()
    print(f'Generated {len(MODELS)} model pages, catalogue, finance and homepage sections.')
