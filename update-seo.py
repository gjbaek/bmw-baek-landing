# -*- coding: utf-8 -*-
"""Refresh search files from the visible page. Run after changing FAQ copy or origin."""
from pathlib import Path
from html.parser import HTMLParser
from bs4 import BeautifulSoup
import json
import re

ROOT = Path(__file__).parent
ORIGIN = 'https://www.bmwgjbaek.com'

class FAQParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items = []
        self.current = None
        self.part = None
        self.div_depth = 0
        self.faq_depth = None
    def handle_starttag(self, tag, attrs):
        if tag == 'div':
            self.div_depth += 1
            if 'faq-list' in dict(attrs).get('class', '').split(): self.faq_depth = self.div_depth
        if tag == 'details' and self.faq_depth is not None: self.current = {'question': '', 'answer': ''}
        if self.current is not None:
            if tag == 'summary': self.part = 'question'
            if tag == 'div' and dict(attrs).get('class') == 'faq-answer': self.part = 'answer'
    def handle_data(self, data):
        if self.current is not None and self.part: self.current[self.part] += data
    def handle_endtag(self, tag):
        if tag == 'div':
            if self.div_depth == self.faq_depth: self.faq_depth = None
            self.div_depth -= 1
        if tag == 'summary': self.part = None
        if tag == 'details' and self.current:
            self.items.append({key: value.strip() for key,value in self.current.items()})
            self.current = None
            self.part = None

html_path = ROOT / 'dist/index.html'
html = html_path.read_text()
parser = FAQParser()
parser.feed(html)
address = {'@type':'PostalAddress', 'streetAddress':'이태원로 249', 'addressLocality':'용산구', 'addressRegion':'서울특별시', 'addressCountry':'KR'}
schema = {
    '@context':'https://schema.org',
    '@graph':[
        {'@type':'WebSite','@id':ORIGIN+'/#website','url':ORIGIN+'/','name':'BMW 백경재 · 도이치모터스 한남 전시장','inLanguage':'ko-KR','publisher':{'@id':ORIGIN+'/#advisor'}},
        {'@type':'WebPage','@id':ORIGIN+'/#webpage','url':ORIGIN+'/','name':'BMW 백경재 대리 | 도이치모터스 한남 전시장 · 신차·시승 상담','inLanguage':'ko-KR','isPartOf':{'@id':ORIGIN+'/#website'},'mainEntity':{'@id':ORIGIN+'/#advisor'},'about':[{'@id':ORIGIN+'/#advisor'},{'@id':ORIGIN+'/#showroom'}]},
        {'@type':'Person','@id':ORIGIN+'/#advisor','name':'백경재','jobTitle':'대리','description':'BMW Korea 인증 영업직원. BMW 도이치모터스 한남 전시장에서 신차 구매와 시승 상담을 안내합니다.','telephone':'+82-10-8308-9819','email':'gyungjae.baek@deutschmotors.com','image':ORIGIN+'/assets/baek-gyeongjae.webp','url':ORIGIN+'/#advisor','worksFor':{'@type':'Organization','name':'도이치모터스','alternateName':'Deutsch Motors','url':'https://www.deutschmotors.com/'},'workLocation':{'@id':ORIGIN+'/#showroom'},'sameAs':['https://blog.naver.com/back03278','https://www.youtube.com/@bmw_gjbaek','https://www.instagram.com/baek_bmw/']},
        {'@type':'AutoDealer','@id':ORIGIN+'/#showroom','name':'도이치모터스 BMW 한남 전시장','telephone':'+82-2-749-7301','address':address,'parentOrganization':{'@type':'Organization','name':'도이치모터스','url':'https://www.deutschmotors.com/'},'brand':{'@type':'Brand','name':'BMW'},'hasMap':'https://map.naver.com/p/search/도이치모터스%20BMW%20한남%20전시장'},
        {'@type':'FAQPage','@id':ORIGIN+'/#faq','inLanguage':'ko-KR','mainEntity':[{'@type':'Question','name':item['question'],'acceptedAnswer':{'@type':'Answer','text':item['answer']}} for item in parser.items]}
    ]
}
block='<script type="application/ld+json" id="structured-data">\n'+json.dumps(schema,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'\n</script>'
soup = BeautifulSoup(html, 'html.parser')
for old in soup.select('script#structured-data'):
    old.decompose()
soup.head.append(BeautifulSoup(block, 'html.parser'))
soup.select_one('link[rel="canonical"]')['href'] = ORIGIN + '/'
soup.select_one('meta[property="og:url"]')['content'] = ORIGIN + '/'
for tag in soup.select('meta[property="og:image"],meta[name="twitter:image"]'):
    tag['content'] = ORIGIN + '/assets/baek-gyeongjae.webp'
html_path.write_text(str(soup))
privacy_path = ROOT / 'dist/privacy.html'
if privacy_path.exists():
    privacy = re.sub(r'(<link rel="canonical" href=")[^"]+',r'\g<1>'+ORIGIN+'/privacy.html',privacy_path.read_text())
    privacy_path.write_text(privacy)
(ROOT/'dist/robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+ORIGIN+'/sitemap.xml\n')
page_paths = ['/'] + sorted('/' + str(p.parent.relative_to(ROOT / 'dist')) + '/' for p in (ROOT / 'dist').rglob('index.html') if p.parent != ROOT / 'dist')
(ROOT/'dist/sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+ORIGIN+path+'</loc></url>\n' for path in page_paths)+'</urlset>\n')
(ROOT/'dist/llms.txt').write_text('# BMW 백경재 — 도이치모터스 한남 전시장\n\n> 백경재 대리의 BMW 신차 구매 및 시승 상담 안내 페이지. BMW Korea와 도이치모터스 기업 공식 사이트와 별도로 운영됩니다.\n\n## 상담 담당자\n- 이름: 백경재\n- 직책: 대리\n- 소속: 도이치모터스 BMW 한남 전시장\n- 자격: BMW Korea 인증 영업직원 (제공된 명함 기준)\n- 휴대전화: 010-8308-9819\n- 이메일: gyungjae.baek@deutschmotors.com\n\n## 전시장\n- 주소: 서울특별시 용산구 이태원로 249\n- 전시장 전화: 02-749-7301\n\n## 페이지\n- [모델별 안내]('+ORIGIN+'/models/): 신형 X5·7시리즈·iX3 포함 전체 모델 사진과 2026년 12월 공식 가격\n- [신형 3시리즈·i3 미리보기]('+ORIGIN+'/stories/new-3-series/): 공개된 외관·실내 사진. 국내 출시 예정, 출시일·가격 미정(2026.12.26 확인)\n- [BMW 구매 가이드]('+ORIGIN+'/guides/bmw-selection/): 백경재 대리의 모델 선택·색상 취향과 구매 FAQ\n- [이달의 구매 혜택]('+ORIGIN+'/finance/): 적용 기간을 표시한 모델별 리스·할부 지원 조건\n- [상담 안내]('+ORIGIN+'/): 모델 상담, 담당자, 전시장 안내 및 자주 묻는 질문\n- [카카오톡 상담](https://open.kakao.com/o/stXSvxki): 백경재의 오픈채팅 상담\n- [네이버 블로그](https://blog.naver.com/back03278): 백경재의 블로그\n- [인스타그램](https://www.instagram.com/baek_bmw/): 백경재의 인스타그램\n- [BMW는 끼쟁이](https://www.youtube.com/@bmw_gjbaek): 백경재의 유튜브 채널\n- [BMW Korea](https://www.bmw.co.kr/ko/index.html): 공식 모델 정보\n- [도이치모터스](https://www.deutschmotors.com/): 공식 딜러사 정보\n\n## 정보 범위\n신형 X5, 7시리즈, iX3, 5시리즈, X3를 포함한 모델 상담. 가격, 프로모션, 재고, 시승 가능 여부, 출고 일정은 고정된 정보가 아니며 상담 시점에 확인이 필요합니다.\n\n## 자주 묻는 질문\n'+''.join('\n### '+i['question']+'\n'+i['answer']+'\n' for i in parser.items))
print(f'Updated schema, canonical, robots, sitemap and llms.txt. FAQ entries: {len(parser.items)}')
