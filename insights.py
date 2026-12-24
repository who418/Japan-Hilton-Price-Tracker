import calendar, os, random, re, statistics
from datetime import date, timedelta
from urllib.parse import urlsplit
import streamlit as st
import requests

PAGES = {
    "二世谷希爾頓": "https://www.tripadvisor.com/Hotel_Review-g321549-d1149491-Reviews-Hilton_Niseko_Village-Niseko_cho_Abuta_gun_Hokkaido.html",
    "二世谷 Hinode Hills": "https://www.tripadvisor.com/Hotel_Review-g321549-d17675205-Reviews-Hinode_Hills_Niseko_Village-Niseko_cho_Abuta_gun_Hokkaido.html",
    "二世谷 The Green Leaf": "https://www.tripadvisor.com/Hotel_Review-g321549-d301359-Reviews-The_Green_Leaf_Niseko_Village_Tapestry_Collection_by_Hilton-Niseko_cho_Abuta_gun_Hokkai.html",
    "東京康萊德": "https://www.tripadvisor.com/Hotel_Review-g1066451-d571809-Reviews-Conrad_Tokyo-Minato_Tokyo_Tokyo_Prefecture_Kanto.html",
    "東京希爾頓（新宿）": "https://www.tripadvisor.com/Hotel_Review-g14133673-d304289-Reviews-Hilton_Tokyo-Nishishinjuku_Shinjuku_Tokyo_Tokyo_Prefecture_Kanto.html",
    "東京台場希爾頓": "https://www.tripadvisor.com/Hotel_Review-g14134368-d302399-Reviews-Hilton_Tokyo_Odaiba-Daiba_Minato_Tokyo_Tokyo_Prefecture_Kanto.html",
    "東京灣希爾頓（舞濱）": "https://www.tripadvisor.com/Hotel_Review-g14134868-d304292-Reviews-Hilton_Tokyo_Bay-Maihama_Urayasu_Chiba_Prefecture_Kanto.html",
    "成田希爾頓": "https://www.tripadvisor.com/Hotel_Review-g298161-d307183-Reviews-Hilton_Tokyo_Narita_Airport_hotel-Narita_Chiba_Prefecture_Kanto.html",
    "橫濱希爾頓": "https://www.tripadvisor.com/Hotel_Review-g14134875-d25748410-Reviews-Hilton_Yokohama-Minatomirai_Nishi_Yokohama_Kanagawa_Prefecture_Kanto.html",
    "小田原希爾頓溫泉度假村": "https://www.tripadvisor.com/Hotel_Review-g1021278-d486944-Reviews-Hilton_Odawara_Resort_Spa-Odawara_Kanagawa_Prefecture_Kanto.html",
    "東京有明希爾頓逸林": "https://www.tripadvisor.com/Hotel_Review-g14134362-d15083542-Reviews-DoubleTree_by_Hilton_Tokyo_Ariake-Ariake_Koto_Tokyo_Tokyo_Prefecture_Kanto.html",
    "橫濱港未來希爾頓花園": "https://www.tripadvisor.com/Hotel_Review-g14134875-d34125925-Reviews-Hilton_Garden_Inn_Yokohama_Minatomirai-Minatomirai_Nishi_Yokohama_Kanagawa_Prefectu.html",
    "舊輕井澤 KIKYO": "https://www.tripadvisor.jp/Hotel_Review-g325581-d13820948-Reviews-Kyukaruizawa_Kikyo_Curio_Collection_by_Hilton-Karuizawa_machi_Kitasaku_gun_Nagano_Pre.html",
    "名古屋希爾頓": "https://www.tripadvisor.com/Hotel_Review-g14134968-d304246-Reviews-Hilton_Nagoya-Sakae_Naka_Nagoya_Aichi_Prefecture_Tokai_Chubu.html",
    "富山希爾頓逸林": "https://www.tripadvisor.com/Hotel_Review-g298126-d24968731-Reviews-Doubletree_by_Hilton_Toyama-Toyama_Toyama_Prefecture_Hokuriku_Chubu.html",
    "大阪華爾道夫": "https://www.tripadvisor.com/Hotel_Review-g298566-d32993428-Reviews-Waldorf_Astoria_Osaka-Osaka_Osaka_Prefecture_Kinki.html",
    "ROKU KYOTO": "https://www.tripadvisor.com/Hotel_Review-g298564-d23331390-Reviews-ROKU_KYOTO_LXR_Hotels_Resorts-Kyoto_Kyoto_Prefecture_Kinki.html",
    "大阪康萊德": "https://www.tripadvisor.com/Hotel_Review-g298566-d12279129-Reviews-Conrad_Osaka-Osaka_Osaka_Prefecture_Kinki.html",
    "大阪梅田 Canopy": "https://www.tripadvisor.com/Hotel_Review-g298566-d27951898-Reviews-Canopy_by_Hilton_Osaka_Umeda-Osaka_Osaka_Prefecture_Kinki.html",
    "大阪希爾頓": "https://www.tripadvisor.com/Hotel_Review-g298566-d307425-Reviews-Hilton_Osaka-Osaka_Osaka_Prefecture_Kinki.html",
    "京都希爾頓": "https://www.tripadvisor.com/Hotel_Review-g298564-d27956605-Reviews-Hilton_Kyoto-Kyoto_Kyoto_Prefecture_Kinki.html",
    "大阪城希爾頓逸林": "https://www.tripadvisor.com/Hotel_Review-g14127623-d27150290-Reviews-DoubleTree_by_Hilton_Osaka_Castle-Chuo_Osaka_Osaka_Prefecture_Kinki.html",
    "京都站希爾頓逸林": "https://www.tripadvisor.com/Hotel_Review-g298564-d13223314-Reviews-DoubleTree_by_Hilton_Kyoto_Station-Kyoto_Kyoto_Prefecture_Kinki.html",
    "京都東山希爾頓逸林": "https://www.tripadvisor.com/Hotel_Review-g298564-d25576700-Reviews-DoubleTree_by_Hilton_Kyoto_Higashiyama-Kyoto_Kyoto_Prefecture_Kinki.html",
    "京都四條烏丸希爾頓花園": "https://www.tripadvisor.com/Hotel_Review-g298564-d24899731-Reviews-Hilton_Garden_Inn_Kyoto_Shijo_Karasuma-Kyoto_Kyoto_Prefecture_Kinki.html",
    "廣島希爾頓": "https://www.tripadvisor.com/Hotel_Review-g298561-d24058218-Reviews-Hilton_Hiroshima-Hiroshima_Hiroshima_Prefecture_Chugoku.html",
    "福岡海鷹希爾頓": "https://www.tripadvisor.com/Hotel_Review-g14127491-d549539-Reviews-Hilton_Fukuoka_Sea_Hawk-Chuo_Fukuoka_Fukuoka_Prefecture_Kyushu.html",
    "長崎希爾頓": "https://www.tripadvisor.com/Hotel_Review-g298568-d23508640-Reviews-Hilton_Nagasaki-Nagasaki_Nagasaki_Prefecture_Kyushu.html",
    "宮古島 Canopy 度假村": "https://www.tripadvisor.com/Hotel_Review-g680765-d34159931-Reviews-Canopy_by_Hilton_Okinawa_Miyako_Island_Resort-Miyakojima_Okinawa_Prefecture_Kyushu.html",
    "沖繩北谷希爾頓度假村": "https://www.tripadvisor.com/Hotel_Review-g1025634-d6522582-Reviews-Hilton_Okinawa_Chatan_Resort-Chatan_cho_Nakagami_gun_Okinawa_Prefecture_Kyushu.html",
    "沖繩瀨底希爾頓度假村": "https://www.tripadvisor.com/Hotel_Review-g1120808-d19992016-Reviews-Hilton_Okinawa_Sesoko_Resort-Motobu_cho_Kunigami_gun_Okinawa_Prefecture_Kyushu.html",
    "沖繩宮古島希爾頓度假村": "https://www.tripadvisor.com/Hotel_Review-g680765-d25352350-Reviews-Hilton_Okinawa_Miyako_Island_Resort-Miyakojima_Okinawa_Prefecture_Kyushu.html",
    "那霸希爾頓逸林": "https://www.tripadvisor.com/Hotel_Review-g298224-d1090677-Reviews-DoubleTree_by_Hilton_Hotel_Naha-Naha_Okinawa_Prefecture_Kyushu.html",
    "那霸首里城希爾頓逸林（至 2026/12）": "https://www.tripadvisor.com/Hotel_Review-g298224-d302272-Reviews-DoubleTree_by_Hilton_Naha_Shuri_Castle-Naha_Okinawa_Prefecture_Kyushu.html",
    "沖繩北谷希爾頓逸林度假村": "https://www.tripadvisor.com/Hotel_Review-g1025634-d13646563-Reviews-DoubleTree_by_Hilton_Okinawa_Chatan_Resort-Chatan_cho_Nakagami_gun_Okinawa_Prefectur.html",
    "名古屋康萊德": "https://www.tripadvisor.com/Hotel_Review-g14127381-d34382268-Reviews-Conrad_Nagoya-Naka_Nagoya_Aichi_Prefecture_Tokai_Chubu.html",
    "Cuvée J2 Hôtel Osaka by Onko Chishin": "https://www.tripadvisor.com/Hotel_Review-g14127623-d27492744-Reviews-Cuvee_J2_Hotel_Osaka_by_Onko_Chishin-Chuo_Osaka_Osaka_Prefecture_Kinki.html",
    "FAUCHON L’Hotel Kyoto": "https://www.tripadvisor.com/Hotel_Review-g298564-d23259874-Reviews-Fauchon_Hotel_Kyoto-Kyoto_Kyoto_Prefecture_Kinki.html",
    "Five Spring Resort The Shirahama": "https://www.tripadvisor.com/Hotel_Review-g1121351-d28653176-Reviews-Five_Spring_Resort_The_Shirahama-Shirahama_cho_Nishimuro_gun_Wakayama_Prefecture_Kin.html",
    "長樂館 Hotel Chourakukan": "https://www.tripadvisor.com/Hotel_Review-g298564-d302821-Reviews-Hotel_Chourakukan-Kyoto_Kyoto_Prefecture_Kinki.html",
    "神戶港灣 La Suite": "https://www.tripadvisor.com/Hotel_Review-g298562-d1226619-Reviews-Hotel_La_Suite_Kobe_Harborland-Kobe_Hyogo_Prefecture_Kinki.html",
    "川奈飯店 Kawana Hotel": "https://www.tripadvisor.com/Hotel_Review-g298123-d321242-Reviews-Resort_Hotel_Kawana-Ito_Shizuoka_Prefecture_Tokai_Chubu.html",
    "名古屋觀光飯店 ESPACIO（全館參考價）": "https://www.tripadvisor.com/Hotel_Review-g14127381-d299367-Reviews-Nagoya_Kanko_Hotel-Naka_Nagoya_Aichi_Prefecture_Tokai_Chubu.html",
    "志摩觀光飯店 The Bay Suites": "https://www.tripadvisor.com/Hotel_Review-g1019679-d1165601-Reviews-Shima_Kanko_Hotel_The_Bay_Suites-Shima_Mie_Prefecture_Tokai_Chubu.html",
    "SOWAKA": "https://www.tripadvisor.com/Hotel_Review-g298564-d15555855-Reviews-Sowaka-Kyoto_Kyoto_Prefecture_Kinki.html",
    "高輪花香路": "https://www.tripadvisor.com/Hotel_Review-g14131019-d12960004-Reviews-Takanawa_Hanakohro-Takanawa_Minato_Tokyo_Tokyo_Prefecture_Kanto.html",
    "東京車站飯店": "https://www.tripadvisor.com/Hotel_Review-g14129528-d310308-Reviews-The_Tokyo_Station_Hotel-Marunouchi_Chiyoda_Tokyo_Tokyo_Prefecture_Kanto.html",
    "The Tower Hotel Nagoya": "https://www.tripadvisor.com/Hotel_Review-g14127381-d20951530-Reviews-THE_TOWER_HOTEL_NAGOYA-Naka_Nagoya_Aichi_Prefecture_Tokai_Chubu.html",
    "高山希爾頓度假村": "https://www.tripadvisor.com/Hotel_Review-g298113-d479500-Reviews-Hilton_Takayama_Resort-Takayama_Gifu_Prefecture_Tokai_Chubu.html",
    "東京雅敘園": "https://www.tripadvisor.com/Hotel_Review-g1066450-d557525-Reviews-Gajoen_Tokyo-Meguro_Tokyo_Tokyo_Prefecture_Kanto.html",
    "Hilton Club The Bay Forest Odawara": "https://www.tripadvisor.com/Hotel_Review-g1021278-d14155929-Reviews-Hilton_Club_The_Bay_Forest_Odawara-Odawara_Kanagawa_Prefecture_Kanto.html",
    "Hilton Grand Vacations Club Tradimo Kyoto Gojo": "https://www.tripadvisor.com/Hotel_Review-g298564-d34221375-Reviews-Hilton_Grand_Vacations_Club_Tradimo_Kyoto_Gojo-Kyoto_Kyoto_Prefecture_Kinki.html",
    "Hilton Club The Beach Resort Sesoko": "https://www.tripadvisor.com/Hotel_Review-g1120808-d23690729-Reviews-Hilton_Club_The_Beach_Resort_Sesoko-Motobu_cho_Kunigami_gun_Okinawa_Prefecture_Kyush.html",
}


def holidays():
    result = {}

    def add(dt, label):
        result.setdefault(dt, []).append(label)

    add(date(2026, 12, 25), "台｜行憲紀念日")
    for country, items in [
        (
            "日",
            "0101元日 0111成人之日 0211建國紀念日 0223天皇誕生日 0321春分 0322春分補假 0429昭和之日 0503憲法紀念日 0504綠之日 0505兒童節 0719海之日 0811山之日 0920敬老日 0923秋分 1011運動日 1103文化日 1123勤勞感謝日",
        ),
        (
            "台",
            "0101元旦 0204小年夜 0205除夕 0206春節 0207春節 0208春節 0209春節補假 0210春節補假 0228和平紀念日 0301和平紀念日補假 0404兒童節 0405清明節 0406兒童節補假 0430勞動節補假 0501勞動節 0609端午節 0915中秋節 0928教師節 1010國慶日 1011國慶補假 1025光復紀念日 1224行憲補假 1225行憲紀念日 1231元旦補假",
        ),
    ]:
        for val in items.split():
            add(date(2027, int(val[:2]), int(val[2:4])), country + "｜" + val[4:])
    return result


DAYS = holidays()


def bands(rates):
    from bisect import bisect_left, bisect_right

    values = sorted(rates.values())

    def band(p):
        q = (bisect_left(values, p) + bisect_right(values, p)) / (2 * len(values))
        return sum(q >= v for v in [0.1, 0.3, 0.7, 0.9])

    return {d: band(p) for d, p in rates.items()}


def spikes(rates):
    out = {}
    for d, p in rates.items():
        peers = [
            rates[d + timedelta(weeks=i)]
            for i in range(-4, 5)
            if i and d + timedelta(weeks=i) in rates
        ]
        if len(peers) >= 4:
            ref = statistics.median(peers)
            if p >= 1.5 * ref or p <= 0.7 * ref:
                out[d] = (ref, p / ref - 1, len(peers))
    return out


def jump(m):
    st.session_state.month = m


def heatmap(rates, months, money, awards, colors, flags):
    st.subheader("全年房價分布")
    st.caption(
        "每格代表一天。顏色依這家飯店所有已取得的未來房價分組。灰色缺價，滑鼠移至日期可看明細。"
    )
    st.markdown(
        '<div class="heatlegend">'
        + "".join(
            f'<span class="q{i}">{x}</span>'
            for i, x in enumerate(
                ["最低 10%", "10–30%", "中間 40%", "70–90%", "最高 10%"]
            )
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    years = sorted({m.year for m in months})
    year = st.radio(
        "報價年度",
        years,
        index=years.index(max(years, key=lambda y: sum(d.year == y for d in rates))),
        horizontal=True,
    )
    if year:
        st.markdown(f"**{year} 年**")
        markup = (
            '<div class="scroll"><div class="heat"><strong>日期</strong>'
            + "".join(f"<b>{d}</b>" for d in range(1, 32))
        )
        summary = []
        for k in range(1, 13):
            m = date(year, k, 1)
            markup += f"<strong>{k}月</strong>"
            ds = []
            for i in range(1, 32):
                if i > calendar.monthrange(year, k)[1]:
                    markup += "<i></i>"
                    continue
                d = date(year, k, i)
                title = f"{d} · " + " ".join(DAYS.get(d, []))
                if d not in rates:
                    markup += f'<i class="empty" title="{title} 無報價"></i>'
                    continue
                ds.append(d)
                title += f" {money(rates[d])}"
                if d in awards:
                    title += f" · {awards[d]:,} pts"
                markup += f'<i class="q{colors[d]}" title="{title}">{"•" if d in flags else ""}</i>'
            if ds:
                best = min(ds, key=rates.get)
                pts = [awards[d] for d in ds if d in awards]
                summary.append(
                    {
                        "月份": f"{k:02d} 月",
                        "報價天數": len(ds),
                        "最低入住日": str(best),
                        "最低價": money(rates[best]),
                        "平均價": money(statistics.mean(rates[d] for d in ds)),
                        "最低點數（有房價日）": f"{min(pts):,}" if pts else "—",
                    }
                )
        st.markdown(markup + "</div></div>", unsafe_allow_html=True)
        st.dataframe(summary, hide_index=True)
    st.caption(
        "圓點表示與近期同星期相比異常高或低。手機可左右滑動。報價不完整的月份不宜直接比較平均值。"
    )
    st.markdown("**前往有報價的月份**")
    cols = st.columns(4)
    for i, m in enumerate(months):
        cols[i % 4].button(
            f"{m:%Y / %m}",
            on_click=jump,
            args=(m,),
            key="jump" + str(m),
            use_container_width=True,
        )
    st.caption("選好後回到「房價月曆」查看。")


def events(shown, flags, m, second, money):
    st.subheader("房價異常")
    st.caption(
        "以當日前後各 4 週的同星期房價中位數為基準，至少要有 4 筆。高出 50% 或低 30% 時標記。僅反映價格差異，無法推斷實際住房率。"
    )
    rows = []
    for d in sorted(shown):
        if d in flags:
            base, delta, count = flags[d]
            rows.append(
                {
                    "入住": str(d),
                    "當晚": money(shown[d]),
                    "同星期中位數": money(base),
                    "差異": f"{delta:+.0%}",
                    "樣本數": count,
                    "當日假期": "、".join(DAYS.get(d, [])) or "—",
                }
            )
    if rows:
        st.table(rows)
    else:
        st.info("這兩個月未找到符合門檻的日期，或同星期樣本不足。")
    st.subheader("台灣與日本假日")
    st.caption("內建範圍 2026/12/24 至 2027/12/31，含補假，不含學校假期。")
    for d in sorted(DAYS):
        if d.replace(day=1) in (m, second):
            st.write(f"{d}　" + "　".join(DAYS[d]))
    if date(2027, 2, 1) in (m, second):
        st.caption("2/12（五）是一般工作日。日本若 2/12 請假，可從 2/11 連休至 2/14。")


def text_value(value):
    if isinstance(value, str):
        return value
    if not isinstance(value, list):
        return ""
    chunks = [
        x for x in value if isinstance(x, dict) and isinstance(x.get("value"), str)
    ]
    return next(
        (x["value"] for x in chunks if x.get("primary")),
        chunks[0]["value"] if chunks else "",
    )


def read_reviews(lid, key):
    r = requests.get(
        "https://terra.tripadvisor.com/api/locations/" + lid + "/reviews",
        headers={"X-API-Key": key, "Accept": "application/json"},
        params={"version": 1, "language": "primary", "page": 1, "size": 10},
        timeout=15,
        allow_redirects=False,
    )
    r.raise_for_status()
    rows = {}
    for item in r.json()["data"]:
        body = text_value(item.get("text"))
        if not body.strip():
            continue
        url = item.get("url") or ""
        host = urlsplit(url).hostname or ""
        if not (
            url.startswith("https://")
            and re.fullmatch(
                r"(www\.)?tripadvisor\.(com|jp|com.tw|co.uk|ca|com.au)", host
            )
        ):
            url = ""
        rows[str(item["id"])] = (
            text_value(item.get("title")),
            body,
            str(item.get("publish_ts", ""))[:10],
            url,
        )
    return list(rows.values())


def sample(rows):
    return random.sample(rows, min(len(rows), 3))


def reviews(h):
    name = h["name"]
    url = PAGES.get(name)
    st.subheader("旅客評論")
    if url:
        st.link_button("前往 Tripadvisor 查看此館評論 ↗", url)
    if h["id"] == "3849":
        st.caption("此連結為名古屋觀光飯店全館，可能包含其他樓層的評論。")
    st.caption(
        "從授權 API 本次回傳的最多 10 則評論抽取 3 則，不重複。少於 3 則時全部顯示。"
    )
    key = os.getenv("TRIPADVISOR_TERRA_KEY")
    if not key:
        try:
            key = st.secrets.get("TRIPADVISOR_TERRA_KEY")
        except (FileNotFoundError, KeyError):
            key = None
    selected = []
    if key and url:
        if st.button("從 Tripadvisor 抽 3 則", key="terra" + name):
            try:
                selected = sample(read_reviews(re.search(r"-d(\d+)-", url)[1], key))
                if not selected:
                    st.info("本次沒有可顯示的評論。")
            except (
                requests.RequestException,
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
            ):
                st.warning("無法取得評論，請檢查 Terra 授權、配額或稍後重試。")
    else:
        st.info(
            "尚未連接 Tripadvisor Terra。可直接開啟評論頁，或在下方貼入手邊的評論試用。"
        )
    for title, body, day, link in selected:
        with st.container(border=True):
            st.caption("Tripadvisor　·　" + day)
            if title:
                st.text(title)
            st.text(body)
            st.link_button("查看原文", link or url)
    with st.expander("免金鑰試用 · 從自行提供的評論抽樣"):
        data = st.text_area(
            "每則評論間用一行 --- 分隔。請勿貼入個資。",
            key="input_review" + name,
            height=150,
        )
        rows = list(
            dict.fromkeys(
                x.strip()
                for x in re.split(r"(?m)^[ \t]*---[ \t]*\r?$", data)
                if x.strip()
            )
        )
        if st.button("隨機抽取最多 3 則", disabled=not rows):
            for body in sample(rows):
                st.text(body)


CSS = """<style>
.block-container{max-width:1450px;padding:3.8rem 2rem 4rem}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:.68rem}
[data-testid="stMetric"]{background:#102d48;color:#fff;padding:12px 18px;border-radius:14px}
[data-testid="stMetric"] *{color:white!important}
[data-testid="stMetricValue"]{font-size:1.65rem!important}
[data-testid="stTabs"] button p{font-size:15px;font-weight:550}
.heading{color:#1d8079;font-weight:700;letter-spacing:2px;font-size:12px}
.bay{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,470px),1fr));gap:14px}
.bay section{border:1px solid #dbe3ec;background:white;color:#182d48;padding:10px;border-radius:18px;text-align:center;container-type:inline-size}
.bay h3{font-size:19px;padding:10px;color:#18354b}
.days{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}
.days b{font-size:13px;color:#63758b;padding:4px}
.bay .days a,.days span{padding:7px 0;border-radius:9px;text-decoration:none;font-weight:600;line-height:1.5;color:#193a4b}
.days small{display:block;font-size:min(13px,2.55cqw);font-weight:550}
.days .points{font-size:min(12px,2.28cqw);opacity:.8;font-weight:450}
.days a:hover{outline:2px solid #1c74ad}
.days em{font-size:10px;font-style:normal;margin-left:2px}
.q0,.bay .days .q0{background:#087669;color:white}
.q1{background:#c8eee0;color:#105544}
.q2{background:#eff3f8;color:#23405b}
.q3{background:#ffebcb;color:#864316}
.q4,.bay .days .q4{background:#ffcebd;color:#902e1b}
.days .under{box-shadow:inset 0 -3px #3382cd}
.heatlegend{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}
.heatlegend span{padding:6px 10px;border-radius:8px;font-size:13px}
.scroll{overflow-x:auto}
.heat{display:grid;grid-template-columns:45px repeat(31,1fr);gap:4px;min-width:790px;text-align:center;align-items:center;font-size:12px}
.heat i{display:block;height:25px;line-height:25px;border-radius:4px;font-style:normal;font-weight:700}
.heat .empty{background:#929caa36}
.heat i:hover{outline:2px solid #2985ca}
@media(max-width:700px){.block-container{padding:3.5rem .8rem}.days{gap:2px}.bay section{padding:6px}.days em{font-size:8px}}
</style>"""
