import re,requests
from datetime import datetime
from bs4 import BeautifulSoup

BASE='https://www.tour.ne.jp/j_hotel/'
def parse(page,expected):
    soup=BeautifulSoup(page,'html.parser')
    if soup.title.get_text().split('の宿泊予約')[0] != expected or '大人2名 / 1泊の料金（諸税込）' not in soup.get_text():
        raise ValueError('頁面條件已變更')
    rates={}
    for a in soup.select('a.Act_low_link_dtl[href*="dp_ymd="]'):
        row=a.find_parent('tr')
        if not row or '日' not in row.th.get_text(): continue
        d=re.search(r'dp_ymd=(\d{8})',a['href'])
        p=re.fullmatch(r'([0-9,]+)円',a.get_text(strip=True))
        if d and p:
            price=int(p[1].replace(',',''))
            if price>0: rates[datetime.strptime(d[1],'%Y%m%d').date()]=price
    if not rates: raise ValueError('無逐日資料')
    return rates

def fetch(code,expected):
    r=requests.get(BASE+code+'/',timeout=25)
    r.raise_for_status()
    return parse(r.content.decode('utf8'),expected)

POINTS_URL='https://staywithpoints.com/hotel/japan/'

def parse_awards(html):
    from datetime import date
    # Match only explicitly available dates. Avoid rounding the abbreviated k labels.
    if 'Hilton Honors' not in html:
        raise ValueError('無法確認積分計畫')
    labels=set(re.findall(r'Award available on (\d{4}-\d{2}-\d{2})',html))
    raw=html.replace(chr(92)+'"','"')
    pairs=re.findall(r'"date":"([0-9-]{10})","availability":"available","points":([1-9][0-9]*)[,}]',raw)
    result={date.fromisoformat(d):int(p) for d,p in pairs if d in labels}
    if not result and (labels or 'No award availability on' not in html):
        raise ValueError('無法確認點數欄位')
    return result

def fetch_awards(slug):
    url=POINTS_URL+slug
    r=requests.get(url,timeout=20)
    r.raise_for_status()
    if r.url.rstrip('/')!=url:
        raise ValueError('來源變更')
    return parse_awards(r.content.decode('utf8'))
