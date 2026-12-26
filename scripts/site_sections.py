# -*- coding: utf-8 -*-
"""Shared navigation and the advisor-led entry points used on every page."""
from html import escape as e
from advisor_content import home_teaser, GUIDE_PATH
from pathlib import Path
import json
import re

PRICES = json.loads((Path(__file__).resolve().parents[1] / 'data/prices.json').read_text())
CHECKED = PRICES['checkedAt'].replace('-', '.')
CHANNEL_VIDEOS = {
    'x5': ('4ppkYS7CSZU', '신형 X5 40 M 스포츠 카본블랙 실물 리뷰', '2026.12.23'),
    '7-series': ('IYFVRu_Exw0', '신형 7시리즈 공개, 디자인부터 출고 상담까지', '2026.11.12'),
    'ix3': ('3JB_neZOmIE', '신형 iX3 실물 공개', '2026.11.24'),
    '5-series': ('Ph6KJFs9d9w', '5시리즈 12월 혜택과 실제 출고 리뷰', '2026.12.13'),
    'x6': ('6u5bIrkNKa8', 'X6, 패밀리카로 고민 중이라면?', '2026.12.25'),
    'ix1': ('cSf0zSl0C1k', 'iX1 출고기, 통영까지 직접 찾아갔습니다', '2026.12.20'),
    'x3': ('FTq20Wlhfc0', 'X3 20 도이치 에디션 실차 리뷰', '2026.11.29'),
    'i5': ('jt-eBhQODvM', 'i5 M60, 601마력 전기 세단', '2026.11.21'),
    'x2': ('6zRXgwaQ_lg', 'X2 xDrive20i M 스포츠', '2026.11.20'),
}
PROMO_VIDEO = ('3o3QXwPNaXs', '12월 연말 프로모션 총정리', '2026.12.01')


def won(man):
    eok, rest = divmod(man, 10000)
    return ' '.join(x for x in [f'{eok}억' if eok else '', f'{rest:,}만' if rest else ''] if x) + ' 원'


def price_from(slug):
    groups = PRICES['models'].get(slug)
    return won(min(r['price'] for r in groups[0]['rows'])) + '부터' if groups else ''


def video_link(video, label='백경재 대리 영상'):
    key, title, day = video
    return f'<a class="advisor-video" href="https://www.youtube.com/watch?v={key}" target="_blank" rel="noopener noreferrer"><img src="https://i.ytimg.com/vi/{key}/mqdefault.jpg" width="320" height="180" alt="" loading="lazy"><span><small>{label} · {day}</small><strong>{e(title)}</strong></span><span class="sr-only"> (새 창)</span></a>'


def model_video(slug):
    return video_link(CHANNEL_VIDEOS[slug]) if slug in CHANNEL_VIDEOS else ''


def price_of(slug, trim):
    return next(r['price'] for g in PRICES['models'][slug] for r in g['rows'] if r['trim'] == trim)


def fill(text):
    """모델 소개 문장의 {p:모델:트림} 가격과 {d:모델:트림:모델:트림} 차액을 가격표에서 채운다."""
    def diff(m):
        gap = price_of(m[3], m[4]) - price_of(m[1], m[2])
        assert gap > 0, f'가격 순서가 바뀜: {m[0]}'
        return won(gap)
    text = text.replace('{period}', PRICES['period'])
    text = re.sub(r'\{p:([^:}]+):([^}]+)\}', lambda m: won(price_of(m[1], m[2])), text)
    return re.sub(r'\{d:([^:}]+):([^:}]+):([^:}]+):([^}]+)\}', diff, text)


def short_name(model):
    return re.sub(r' (세단|레이블)$', '', model['name'])


def price_section(slug, name='BMW'):
    groups = PRICES['models'].get(slug)
    if not groups:
        return ''
    tables = ''
    for group in groups:
        rows = ''.join(f'<tr><th scope="row">{e(r["trim"])}</th><td>{won(r["price"])}</td></tr>' for r in group['rows'])
        title = f'<caption>{e(group["title"])}</caption>' if group['title'] else '<caption class="sr-only">트림별 가격</caption>'
        tables += f'<table>{title}<tbody>{rows}</tbody></table>'
    launch = '신형 X5 가격은 BMW 코리아의 12월 2일 출시 발표 기준입니다. ' if any(g.get('launch') for g in groups) else ''
    if any(g.get('promo') for g in groups):
        launch = '이전 모델 가격은 12월 공식 혜택 안내에 나온 차량가격입니다. '
    return f'<section class="price-list" id="price"><h2>{PRICES["period"]} {name} 가격표</h2><div class="price-tables">{tables}</div><p class="source-note">{launch}BMW 코리아 권장소비자가격, 부가세 포함. 옵션과 등록비용은 별도이며 예고 없이 바뀔 수 있습니다. <a class="source-link" href="{PRICES["source"]}" target="_blank" rel="noopener noreferrer">공식 가격표 ↗<span class="sr-only"> (새 창)</span></a> · <a class="source-link" href="/price/">다른 모델 가격 보기</a></p></section>'

GROUPS = [
    {'slug': 'sedan', 'name': '세단', 'photo': '5-series', 'intro': '신형 7시리즈와 3·5시리즈, i5·i7 전기 세단.', 'models': ['7-series', 'i7', '3-series', '5-series', 'i5', 'i3', 'm3', 'm5'], 'related': ['2-gran-coupe', '4-gran-coupe', '8-gran-coupe', 'i4', '3-touring', 'm3-touring', 'm5-touring'], 'relatedTitle': '그란 쿠페·투어링도 비교하기'},
    {'slug': 'suv', 'name': 'SUV', 'photo': 'x3', 'intro': '신형 X5와 iX3, X1부터 X7까지.', 'models': ['x5', 'ix3', 'x1', 'x2', 'x3', 'x4', 'x6', 'x7', 'ix1', 'ix2', 'ix', 'xm', 'x5-m', 'x6-m'], 'related': [], 'relatedTitle': ''},
    {'slug': 'hatchback', 'name': '해치백', 'photo': '1-series', 'intro': '5도어 해치백 1시리즈.', 'models': ['1-series'], 'related': ['2-active-tourer', '2-gran-coupe', 'x1'], 'relatedTitle': '액티브 투어러·그란 쿠페·X1 비교'}
]


def header():
    return '''<a class="skip" href="#main">본문으로 바로가기</a><header class="header site-header"><a class="brand" href="/" aria-label="백경재 대리 개인 상담 사이트 홈"><img class="brand-portrait" src="/assets/baek-gyeongjae.webp" width="46" height="46" alt="백경재 대리"><span><strong class="dealer-brand-name">백경재 대리</strong><small>BMW 도이치모터스 · 한남 전시장</small></span></a><nav class="desktop-nav" aria-label="주요 메뉴"><a href="/models/">BMW 라인업</a><a href="/price/">가격표</a><a href="/finance/">프로모션</a><a href="/showroom/">한남 전시장</a><a href="/#advisor">백경재 소개</a><a href="/#videos">유튜브</a></nav><a class="header-contact" href="https://open.kakao.com/o/stXSvxki" target="_blank" rel="noopener noreferrer">카카오톡 상담 <span aria-hidden="true">↗</span><span class="sr-only"> (새 창)</span></a></header><aside class="personal-site-notice">백경재 대리가 직접 운영하는 개인 상담 사이트입니다. <span>BMW Korea 기업 공식 홈페이지와 별도로 운영됩니다.</span></aside>'''


def group_cards(models):
    by_slug = {m['slug']: m for m in models}
    cards = []
    for group in GROUPS:
        model = by_slug[group['photo']]
        cards.append(f'''<a class="lineup-entry" href="/models/{group['slug']}/"><div><span class="lineup-eyebrow">BMW 라인업</span><h3>{group['name']}</h3></div><img src="{model['variants'][0]['image']}" width="1128" height="921" alt="{e(model['name'])} 대표 이미지" loading="lazy"><p>{group['intro']}</p><span class="lineup-action">모델 고르기 <span aria-hidden="true">→</span></span></a>''')
    return '<div class="lineup-entries">' + ''.join(cards) + '</div>'


def lineup_hub(models):
    return f'''<section class="wrap lineup-hub"><p class="kicker">백경재 대리의 모델 안내</p><h1>BMW 라인업</h1><p class="lead">세단·SUV·해치백으로 나눴습니다. 가격만 빠르게 보려면 <a class="source-link" href="/price/">전체 가격표</a>로 가세요.</p>{group_cards(models)}<p class="lineup-other">쿠페·컨버터블·투어링도 찾으시나요? <a href="/models/all/">전체 모델 보기 →</a></p><div class="advisor-intro-note"><img src="/assets/baek-gyeongjae.webp" width="64" height="64" alt="백경재 대리"><p>연식과 옵션은 무엇이 다른지,<br>원하는 색상은 언제 출고되는지 궁금하신가요?</p><a href="{GUIDE_PATH}">구매 가이드 보기 →</a></div></section>'''


def category_pages(models, card, write_page, document):
    by_slug = {m['slug']: m for m in models}
    for group in GROUPS:
        related = ''
        if group['related']:
            note = '<p class="source-note">액티브 투어러는 MPV입니다. 1시리즈와 차체 형태가 다르니 뒷좌석과 짐 공간을 비교해 보세요.</p>' if group['slug'] == 'hatchback' else ''
            related = f'<section class="category-related"><h2>{group["relatedTitle"]}</h2>{note}<div class="catalog-grid">' + ''.join(card(by_slug[slug]) for slug in group['related']) + '</div></section>'
        body = f'''<div class="wrap breadcrumb"><a href="/models/">BMW 라인업</a><span>/</span>{group['name']}</div><section class="wrap category-models"><p class="kicker">백경재 대리의 모델 안내</p><h1>BMW {group['name']}</h1><p class="lead">{group['intro']}<br>가격은 {PRICES["period"]} 공식 가격표 기준입니다.</p><div class="lineup-tabs" aria-label="라인업 선택">{''.join(f'<a href="/models/{g["slug"]}/" aria-current="{"page" if g["slug"] == group["slug"] else "false"}">{g["name"]}</a>' for g in GROUPS)}</div><div class="catalog-grid">{''.join(card(by_slug[slug]) for slug in group['models'])}</div>{related}<p class="lineup-other"><a href="/models/all/">쿠페·투어링·M을 포함한 전체 모델 보기 →</a></p></section>'''
        path = '/models/' + group['slug'] + '/'
        write_page(path, document(f'BMW {group["name"]} 종류와 가격 ({PRICES["period"]}) | 백경재 대리', group['intro'] + f' {PRICES["period"]} BMW 코리아 공식 가격과 사진을 모델별로 비교할 수 있습니다. 도이치모터스 한남 전시장 백경재 대리.', path, body))


def comment_block(model):
    source = model.get('advisorCommentSource')
    label = '백경재 대리의 한 줄 코멘트' if source else '구매 전 확인할 점'
    caption = '영상에서 한 말' if source else '차량 선택 가이드'
    portrait = '<img src="/assets/baek-gyeongjae.webp" width="56" height="56" alt="백경재 대리">' if source else ''
    note = f'<p class="comment-source"><a href="{GUIDE_PATH}#source">모델 안내 영상에서 정리</a> · {e(source["time"])} · {e(source["reviewedAt"])}</p>' if source else ''
    return f'''<aside class="advisor-comment"><div class="comment-author">{portrait}<div><p>{label}</p><span>{caption}</span></div></div><p class="comment-copy">{e(model['advisorComment'])}</p>{note}</aside>'''


def benefit_cards(finance, models):
    by_slug = {m['slug']: m for m in models}
    cards = []
    for benefit in finance['benefits']:
        model = by_slug[benefit.get('photo', benefit['modelSlug'])]
        rows = ''.join(f'''<li class="benefit-row"><div><span>{e(item['label'])}</span><strong>월 최대 {item['monthlyMax']}만 원 × {item['months']}개월</strong></div><p>총 최대 <b>{item['totalMax']:,}만 원</b> 지원</p></li>''' for item in benefit['items'])
        points = ''.join(f'<li>{e(point)}</li>' for point in benefit['points'])
        links = ''.join(f'<a href="/models/{slug}/">{e(by_slug[slug]["name"].replace("BMW ", "").replace(" 세단", "").replace(" 그란 쿠페", ""))} 보기 →</a>' for slug in benefit['slugs'])
        cards.append(f'''<article class="benefit-card" id="benefit-{benefit.get('id', benefit['modelSlug'])}"><div class="benefit-heading"><div><p class="kicker">{'월 납입금 지원' if benefit['items'] else '구매 혜택'}</p><h2>{e(benefit['name'])}</h2></div><img src="{benefit.get('photoImage', model['variants'][0]['image'])}" width="1128" height="921" alt="{e(benefit['name'])} 대표 이미지" loading="lazy"></div>{f'<ul>{rows}</ul>' if rows else ''}<ul class="benefit-points">{points}</ul><p class="benefit-note">{e(benefit['note'])}</p><div class="benefit-links"><a href="{benefit['source']}" target="_blank" rel="noopener noreferrer">BMW 공식 조건 ↗<span class="sr-only"> (새 창)</span></a>{links}</div></article>''')
    return '<div class="benefit-grid">' + ''.join(cards) + '</div>'


def support_table(finance):
    rows = ''.join(f'<tr><th scope="row"><a href="#benefit-{b.get("id", b["modelSlug"])}">{e(b["name"])}</a></th><td>{e(i["label"])}</td><td>{i["monthlyMax"]}만 원 × {i["months"]}개월</td><td>{i["totalMax"]:,}만 원</td></tr>' for b in finance['benefits'] for i in b['items'])
    return f'<section class="support-table" id="support"><h2>차종별 월 납입금 지원</h2><div class="comparison-scroll" role="region" aria-label="차종별 월 납입금 지원 표" tabindex="0"><table><thead><tr><th scope="col">차종</th><th scope="col">구매 방식</th><th scope="col">월 최대 지원</th><th scope="col">총 최대</th></tr></thead><tbody>{rows}</tbody></table></div><p class="source-note">신형 X5, 530e, 8시리즈와 법인 추가 지원은 상담 시 확인해 드립니다.</p></section>'


def support_text(finance):
    top = sorted(((b['name'], max(i['totalMax'] for i in b['items'])) for b in finance['benefits'] if b['items'] and b['modelSlug'] in ('5-series', 'x3', '3-series')), key=lambda x: -x[1])
    return ', '.join(f'{n.replace("BMW ", "")} 최대 {v}만 원' for n, v in top) + ' 등.'


def extra_benefits():
    return '''<section class="extra-benefits"><article id="repurchase"><h2>BMW를 다시 살 때</h2><p>BMW 파이낸셜 서비스를 이용한 적이 있다면 월 납입금을 최대 150만 원까지 더 지원받을 수 있습니다.</p><ul class="benefit-points"><li>신차 또는 인증 중고차 재구매 최대 50만 원</li><li>타던 차를 BMW 공식 인증 중고차로 넘기면 최대 50만 원 추가</li><li>전기차로 재구매하면 최대 50만 원 추가</li></ul><p class="benefit-note">기존 차와 새 차 모두 BMW 파이낸셜 금융상품을 이용해야 하고, 이전 금융계약이 끝난 지 60개월 이내여야 합니다. 신차 지원과 겹치면 그 지원이 끝난 다음 달부터 이어집니다.</p><a class="source-link" href="https://www.bmwfs.co.kr/kr/promotion/detail?idx=1858" target="_blank" rel="noopener noreferrer">BMW 공식 조건 ↗<span class="sr-only"> (새 창)</span></a></article><article id="full-care"><h2>1년 풀케어 프로그램</h2><p>대상 스마트 할부·리스로 구매하면 자주 상하는 부위의 수리를 보장받습니다.</p><ul class="benefit-points"><li>스크래치와 문콕, 찌그러짐</li><li>전면유리 파손</li><li>차 키 분실과 파손</li><li>휠과 타이어 파손 (휠은 타이어와 함께 상했을 때)</li></ul><p class="benefit-note">부위마다 보장 한도와 횟수가 있고, 휠·타이어는 1년 또는 12,000km까지입니다. 대상 상품인지 계약 전에 확인하세요.</p><a class="source-link" href="https://www.bmwfs.co.kr/kr/product/smart-care" target="_blank" rel="noopener noreferrer">보장 범위 보기 ↗<span class="sr-only"> (새 창)</span></a></article></section>'''


def period_label(finance):
    year, month = finance['validFrom'][:7].split('-')
    period = f'{year}년 {int(month)}월'
    return f'''<p class="period-label" data-promotion-period data-from="{finance['validFrom']}" data-through="{finance['validThrough']}" data-period="{period}">{period} 안내 · 적용 {finance['validFrom'].replace('-', '.')}–{finance['validThrough'].replace('-', '.')} · 확인 {finance['checkedAt'].replace('-', '.')}</p>'''


def finance_body(finance, models):
    return f'''<section class="wrap benefits-intro"><p class="kicker">백경재 대리가 정리한 구매 혜택</p><h1>{int(finance["validFrom"][5:7])}월 BMW<br>프로모션</h1><p class="lead">3·5·7시리즈와 X 패밀리, 전기차까지<br>BMW 공식 조건을 모델별로 정리했습니다.</p>{period_label(finance)}{video_link(PROMO_VIDEO)}</section><section class="wrap benefits-content" aria-label="모델별 납입 지원 혜택">{support_table(finance)}<h2 class="benefit-list-title">모델별 조건</h2>{benefit_cards(finance,models)}{extra_benefits()}<p class="source-note">BMW 파이낸셜 서비스의 공개 프로모션을 요약한 정보입니다. 1시리즈와 2시리즈 그란 쿠페는 납입 지원금 없이 스마트 리스·할부 상품만 안내되어 있습니다. 대상 차량·상품·계약 조건에 따라 적용 여부가 달라지며, 지원 금액이 차량 가격에서 바로 할인되는 금액을 뜻하지는 않습니다. 실제 적용 조건은 최종 견적에서 확인해 주세요.</p><section class="benefits-guide" id="finance-guide"><h2>지원 대상인지<br>확인하려면</h2><div class="benefit-checks"><article><span>01</span><h3>관심 있는 모델</h3><p>모델과 트림, 구매 예정 시기를 알려주세요.</p></article><article><span>02</span><h3>생각 중인 구매 방식</h3><p>현금·할부·리스 중 고민하는 방식을 말씀해 주세요.</p></article><article><span>03</span><h3>적용 가능한 혜택</h3><p>지원 기간과 지급 방식, 다른 혜택과의 중복 여부를 확인합니다.</p></article></div><div class="benefit-contact"><img src="/assets/baek-gyeongjae.webp" width="72" height="72" alt="백경재 대리"><div><strong>관심 모델과 구매 방식을 알려주세요.</strong><p>적용 가능한 지원금과 조건을 확인해 드리겠습니다.</p></div><a class="button kakao-button" href="https://open.kakao.com/o/stXSvxki" target="_blank" rel="noopener noreferrer">백경재 대리에게 문의 ↗<span class="sr-only"> (새 창)</span></a></div></section></section>'''


def news_section(models):
    by_slug = {m['slug']: m for m in models}
    ix3, i3 = by_slug['ix3'], by_slug['i3']
    cards = [
        ('판매 중', '신형 iX3', '1회 충전 최대 611km 전기 SUV', price_from('ix3'), ix3['variants'][0]['image'], '/models/ix3/', '모델 보기'),
        ('출시 예정', '신형 3시리즈', '외관과 실내 사진을 먼저 보세요', '국내 가격 미정', '/assets/models/41jm.webp', '/stories/new-3-series/', '사진 보기'),
        ('출시 예정', 'i3 전기 세단', '신형 3시리즈와 함께 공개된 전기차', '국내 가격 미정', i3['variants'][0]['image'], '/models/i3/', '모델 보기'),
    ]
    items = ''.join(f'<a class="news-card" href="{url}"><span class="news-label{" soon" if label == "출시 예정" else ""}">{label}</span><h3>{name}</h3><p>{text}</p><img src="{image}" width="1128" height="921" alt="{name}" loading="lazy"><p class="news-price">{price}</p><span class="news-action">{action} <span aria-hidden="true">→</span></span></a>' for label, name, text, price, image, url, action in cards)
    return f'<section class="section wrap home-news" id="news"><div class="section-heading"><div><p class="eyebrow dark-eyebrow">신차 소식</p><h2>새로 나온 BMW,<br>곧 나올 BMW</h2></div><p class="section-description">{CHECKED} BMW 코리아 <br>공식 라인업 기준입니다.</p></div><div class="news-grid">{items}</div></section>'


UPCOMING = [
    ('41jm', '신형 3시리즈', '가솔린', '3-series/sedan/bmw-3-series-sedan.html'),
    ('51jb', 'i3 50 xDrive', '전기', '3-series/sedan/bmw-i3-sedan.html'),
    ('71jf', 'X5 50e xDrive', '플러그인 하이브리드', 'x-series/suv/bmw-x5.html'),
    ('71hz', '750e xDrive', '플러그인 하이브리드', '7-series/sedan/bmw-7-series-sedan.html'),
    ('21hu', 'iX4 50 xDrive', '전기', 'x-series/suv/bmw-ix4.html'),
    ('61hv', 'iX5 60 xDrive', '전기', 'x-series/suv/bmw-ix5.html'),
    ('51hr', 'iX3 M60 xDrive', '전기', 'm-series/suv/bmw-ix3-m-models.html'),
]


def upcoming_section():
    items = ''.join(f'<li><img src="/assets/models/{code}.webp" width="1128" height="921" alt="{name} 외관" loading="lazy"><div><strong>{name}</strong><span>{fuel}</span><a class="source-link" href="https://www.bmw.co.kr/ko/all-models/{url}" target="_blank" rel="noopener noreferrer">공식 소개 ↗<span class="sr-only"> (새 창)</span></a></div></li>' for code, name, fuel, url in UPCOMING)
    return f'<section class="wrap upcoming" id="upcoming"><h2>출시 예정 모델</h2><p>BMW 코리아 공식 라인업에 출시 예정으로 올라온 모델입니다. 출시일과 가격은 아직 발표되지 않았습니다. ({CHECKED} 확인)</p><ul>{items}</ul></section>'


def home_sections(models, finance):
    month = int(finance['validFrom'][5:7])
    top = [('신형 7시리즈·i7', '리스·렌트 최대 400만 원 지원'), ('이전 7시리즈·i7', '리스·렌트 최대 800만 원 지원'), ('5시리즈', '스마트 리스 최대 500만 원 지원'), ('X3', '일반 할부 이자율 1.86%부터'), ('X6·X7', '스마트 리스 최대 500만 원 지원'), ('3시리즈', '운용리스 최대 150만 원 지원')]
    rows = ''.join(f'<li><strong>{name}</strong><span>{text}</span></li>' for name, text in top)
    return f'''<!-- catalog-home:start -->{news_section(models)}<section class="section wrap home-catalog" id="models" aria-labelledby="models-title"><div class="section-heading"><div><p class="eyebrow dark-eyebrow">백경재 대리의 모델 안내</p><h2 id="models-title">세단, SUV, 해치백<br>차종부터 고르세요</h2></div><p class="section-description">모델마다 사진과 트림별 가격, <br>12월 지원금을 정리했습니다.</p></div>{group_cards(models)}<p class="lineup-other"><a href="/models/all/">쿠페·투어링·M을 포함한 전체 모델 보기 →</a></p></section>{home_teaser()}<section class="section home-benefits" id="finance"><div class="wrap"><div><p class="kicker">할부·리스 혜택</p><h2>{month}월 BMW<br>프로모션</h2>{period_label(finance)}<ul class="home-benefit-list">{rows}</ul><p>이자율은 X3 20 xDrive M 스포츠, 선납 45%, 36개월 기준입니다. 모델과 구매 방식에 따라 조건이 다릅니다.</p><a class="button outline-button" href="/finance/">모델별 혜택 전체 보기 →</a></div><div class="home-benefits-note"><img src="/assets/baek-gyeongjae.webp" width="70" height="70" alt="백경재 대리"><p>같은 모델이라도<br>할부·리스 조건은 다릅니다.</p><span>어떤 방식으로 구매할지 알려주시면 확인해 드리겠습니다.</span>{video_link(PROMO_VIDEO)}</div></div></section><!-- catalog-home:end -->'''
