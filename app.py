import calendar, statistics, csv
from pathlib import Path
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

import streamlit as st
from rates import BASE, fetch

st.set_page_config(page_title="日本 Hilton｜房價月曆", layout="wide")
tz = ZoneInfo("Asia/Taipei")
today = datetime.now(ZoneInfo("Asia/Tokyo")).date()


@st.cache_data(ttl=3600, show_spinner="正在讀取 Travelko 每晚房價…")
def load(code, expected):
    return fetch(code, expected), datetime.now(tz)


with Path(__file__).with_name("hotels.csv").open(encoding="utf-8-sig") as file:
    hotels = [
        h for h in csv.DictReader(file) if h["id"] != "5836" or today < date(2027, 1, 1)
    ]
hotels.sort(key=lambda h: h["id"] != "33")
import insights as ui

st.markdown(
    ui.CSS + '<div class="heading">JAPAN　 /　 HOTEL CALENDAR　　 V6</div>',
    unsafe_allow_html=True,
)
st.title("日本 Hilton 房價月曆")
areas = "北海道 東京 千葉 橫濱 小田原 輕井澤 伊豆 名古屋 高山 富山 三重 京都 大阪 神戶 白濱 廣島 福岡 長崎 沖繩".split()
from benefits import (
    eligible,
    LIST,
    AMEX,
    net,
    compare_view,
    voucher,
    log_view,
    save,
    total,
)


def in_area(hotel, region):
    return region in ("All", hotel["area"]) or (
        region == "東京" and hotel["id"] == "33"
    )


def clear_credit_filter():
    st.session_state.credit_only = False


catalog = hotels
only = st.sidebar.checkbox("只顯示 Aspire Resort Credit 指定飯店", key="credit_only")
if only:
    hotels = [x for x in catalog if eligible(x)]


def area_label(region):
    group = [x for x in catalog if in_area(x, region)]
    return f"{region} ｜ {sum(eligible(x) for x in group)}/{len(group)}"


st.sidebar.caption(f"[官方名單]({LIST}) · 2026/12/24 核對　[Amex 條款]({AMEX})")
balance = st.sidebar.number_input(
    "假設可用額度（美元／半年）", 0.0, 200.0, 200.0, step=10.0
)
usd = st.sidebar.number_input("1 美元折合台幣", 0.01, 1000.0, 32.0, step=0.1)
jpy = st.sidebar.number_input("1 日圓折合台幣", 0.001, 2.0, 0.21, 0.001, format="%.3f")
st.sidebar.caption(
    "匯率為手動假設。每年 1–6 月、7–12 月各最高 US$200。未讀取帳戶，請填交易所屬半年的可用額度。"
)
st.caption(
    "地區數字：Resort Credit 指定館數／總數　·　東京灣同列東京及千葉，All 只計一次。"
)
a, b, c = st.columns([1.2, 1.3, 2])
area = a.selectbox("① 地區", ["All"] + areas, format_func=area_label, key="region")
local = [x for x in hotels if in_area(x, area)]
if only and not local:
    count = sum(in_area(x, area) for x in catalog)
    b.selectbox("② 品牌或聯盟", ["All"], disabled=True)
    c.selectbox("③ 飯店（0 間）", ["無符合條件的飯店"], disabled=True)
    st.warning(
        f"{area}共收錄 {count} 間飯店，目前沒有列入 Aspire Resort Credit 指定名單的飯店。"
    )
    st.button(
        f"取消 Resort Credit 篩選，查看{area}全部 {count} 間飯店",
        type="primary",
        on_click=clear_credit_filter,
    )
    st.stop()
if only:
    st.info(
        f"已套用 Resort Credit 篩選，{area if area != 'All' else '全日本'}有 {len(local)} 間指定飯店。"
    )
brands = ["Hilton", "Conrad", "DoubleTree", "SLH"]
available = {h["brand"] for h in local}
brand = b.selectbox(
    "② 品牌或聯盟",
    ["All"] + [x for x in brands if x in available] + sorted(available - set(brands)),
)
subset = [h for h in local if brand in ("All", h["brand"])]
choices = {h["name"] + " ｜ " + h["brand"]: h for h in subset}
h = choices[c.selectbox(f"③ 飯店（{len(choices)} 間）", list(choices))]
code = h["id"]
st.subheader(h["name"])
with st.expander("Tripadvisor 旅客評論　·　隨機抽 3 則"):
    ui.reviews(h)
st.caption(
    "✓ Resort Credit 指定飯店 · 交易資格另核"
    if eligible(h)
    else "未列入 Resort Credit 名單"
)
if area == "東京" and code == "33":
    st.caption("東京迪士尼周邊 · 實際地址在千葉縣浦安市")
if code == "3849":
    st.warning(
        "資料來源只有名古屋觀光飯店全館底價，無法確認 ESPACIO 專屬房價。請勿當作 SLH 報價。"
    )
if code == "5836":
    st.warning("此館將於 2027/01/01 更換品牌，只顯示 2026 年底前的入住日。")
if brand == "SLH" or h["brand"] == "SLH":
    st.caption("SLH · Small Luxury Hotels of the World 合作飯店")
clubs = {
    "小田原": "oimodgv-hilton-club-the-bay-forest-odawara",
    "京都": "itmmggv-hilton-grand-vacation-club-tradimo-kyoto-gojo",
    "沖繩": "okasogv-hilton-club-the-beach-resort-sesoko",
}
if code:
    URL = BASE + code + "/"
    st.caption(
        f"{h['area']}　/　{h['source_name']}　·　Travelko 兩位成人每晚含稅參考價，非會員價或親子報價"
    )
    st.markdown(
        f"[查詢原始房價]({URL})　 · 　[Hilton 日本飯店](https://www.hilton.com/en/locations/japan/)"
    )
else:
    URL = "https://www.hilton.com/en/hotels/" + clubs[h["area"]] + "/"
    st.info("此館未找到獨立的 Travelko 日曆。可在官網查價後貼上報價，產生月曆。")
    st.link_button("開啟這間飯店的 Hilton 官網", URL)
manual = not code or st.sidebar.checkbox("改用手動報價")
if manual:
    data = st.text_area(
        "每行輸入入住日期、日圓房價（不含千分位）",
        placeholder="2027-05-17,23000\n2027-05-18,21500",
        key="input" + h["name"],
    )
    if not data.strip():
        st.stop()
    rates = {}
    try:
        for row in data.splitlines():
            if not row.strip():
                continue
            ds, ps = row.strip().split(",")
            d = date.fromisoformat(ds.strip())
            price = int(ps)
            if price <= 0 or d in rates:
                raise ValueError
            rates[d] = price
    except ValueError:
        st.error("請檢查重複日期或格式，範例 2027-05-17,23000")
        st.stop()
else:
    args = code, h["source_name"]
    if st.sidebar.button("重新查價", use_container_width=True):
        load.clear(*args)
    cache = st.session_state.setdefault("last_good", {})
    try:
        rates, stamp = load(*args)
        cache[args] = (rates, stamp)
    except Exception:
        if args not in cache:
            st.error(
                "無法核對飯店名稱或取得逐日價格，請開啟原始房價、稍後重試或改用側欄手動報價。"
            )
            st.stop()
        rates, stamp = cache[args]
        st.warning("更新失敗，以下保留本館上次查詢結果。")
    st.sidebar.caption(f"讀取時間（台灣） {stamp:%Y/%m/%d %H:%M} · 快取 1 小時")
rates = {
    d: p for d, p in rates.items() if d >= today and (code != "5836" or d.year <= 2026)
}
if not manual:
    save(code, stamp, rates)
if not rates:
    st.warning("目前沒有未來報價。")
    st.stop()
from rates import POINTS_URL, fetch_awards


@st.cache_data(ttl=3600, show_spinner="讀取 Hilton Honors 逐晚點數…")
def cached_awards(slug):
    return fetch_awards(slug), datetime.now(tz)


slug = h["points_slug"]
awards = {}
overrides = {}
compare = st.sidebar.toggle("比較 Hilton Honors 點數", value=True)
if compare:
    if slug:
        st.sidebar.markdown(f"[查看 StayWithPoints 月曆]({POINTS_URL}{slug})")
        if st.sidebar.button("更新點數"):
            cached_awards.clear(slug)
        try:
            awards, ts = cached_awards(slug)
            st.sidebar.caption(f"點數讀取（台灣） {ts:%Y/%m/%d %H:%M}")
            if not awards:
                st.info("此館目前查不到逐晚點數，仍可在下方貼入官網報價。")
        except Exception:
            st.warning("點數來源暫時無法讀取，可手動補入。現金月曆仍可使用。")
    else:
        st.info("此館尚無自動點數來源，可貼上 Hilton 官網的逐晚點數。")
    with st.expander("補入或修正點數 · 同一天以手動資料優先"):
        pasted = st.text_area(
            "每行填入住日期及點數，用逗號分隔。清空可恢復來源值。",
            placeholder="2027-01-17,51000",
            key="pts" + h["name"],
        )
        for idx, line in enumerate(pasted.splitlines(), 1):
            if not line.strip():
                continue
            try:
                ds, num = line.split(",", 1)
                day = date.fromisoformat(ds.strip())
                qty = int(num.replace(",", ""))
                if qty <= 0 or day in overrides:
                    raise ValueError
                overrides[day] = qty
            except ValueError:
                st.warning(f"第 {idx} 行格式錯誤或日期重複，已略過。")
        awards = {**awards, **overrides}
    st.sidebar.caption("點數與現金可能對應不同房型，請在 Hilton 核對。")
months = sorted({d.replace(day=1) for d in rates})


def move(step):
    st.session_state.month = months[months.index(st.session_state.month) + step]


if st.session_state.get("month") not in months:
    st.session_state.month = months[0]
i = months.index(st.session_state.month)
m = months[i]
second = (m.replace(day=28) + timedelta(days=4)).replace(day=1)
shown = {d: p for d, p in rates.items() if d.replace(day=1) in (m, second)}
n = st.sidebar.slider("連住晚數", 1, 7, 2)
budget = st.sidebar.number_input("每晚預算（日圓）", 0, 1000000, 25000, 1000)
unit = st.sidebar.radio("顯示幣別", ["日圓", "新台幣", "美元"], horizontal=True)
fx = {"日圓": 1, "新台幣": jpy, "美元": jpy / usd}[unit]


def money(p):
    return {"日圓": "¥", "新台幣": "NT$", "美元": "US$"}[unit] + f"{p * fx:,.0f}"


best = min(shown, key=lambda d: (shown[d], d))


def stays():
    for d in sorted(shown):
        nights = [d + timedelta(days=k) for k in range(n)]
        if all(t in shown for t in nights):
            yield sum(shown[t] for t in nights), d, nights[-1] + timedelta(days=1)


offers = sorted(stays())
colors = ui.bands(rates)
flags = ui.spikes(rates)
calendar_tab, year_tab, watch_tab, t1, points_tab, t2, t3 = st.tabs(
    [
        "房價月曆",
        "全年熱力圖",
        "假日與異常",
        "三館比價",
        "點數價值",
        "免費住宿券",
        "房價歷史",
    ]
)
with calendar_tab:
    x, y, z = st.columns([1, 4, 1])
    x.button("‹ 上月", disabled=i == 0, on_click=move, args=(-1,))
    y.selectbox(
        "起始月份",
        months,
        format_func=lambda m: m.strftime("%Y 年 %m 月"),
        key="month",
        label_visibility="collapsed",
    )
    z.button("下月 ›", disabled=i == len(months) - 1, on_click=move, args=(1,))
    a, b, c = st.columns(3)
    a.metric(f"單晚最低 · {best:%m/%d}", money(shown[best]))
    b.metric("每晚中位數", money(statistics.median(shown.values())))
    c.metric(f"最低連住 {n} 晚", money(offers[0][0]) if offers else "—")
    st.caption(
        "綠色偏低，橘紅偏高　·　藍底線為預算內　·　日／台為假日　·　↑↓ 異常價格　·　— 缺資料"
    )

    def panel(month):
        out = f'<section><h3>{month:%Y 年 %m 月}</h3><div class="days">'
        out += "".join(f"<b>{w}</b>" for w in "日一二三四五六")
        for week in calendar.Calendar(6).monthdatescalendar(month.year, month.month):
            for d in week:
                if d.month != month.month:
                    out += "<span></span>"
                    continue
                p = shown.get(d)
                pts = f"{awards[d]:,}" if d in awards else "—"
                line = f'<small class="points">{pts} pts</small>' if compare else ""
                note = "、".join(ui.DAYS.get(d, []))
                badge = "".join(t[0] for t in ui.DAYS.get(d, []))
                if d in flags:
                    badge += "↑" if flags[d][1] > 0 else "↓"
                    note += f"　同星期差異 {flags[d][1]:+.0%}"
                marker = f"<em>{badge}</em>" if badge else ""
                if not p:
                    out += f'<span style="color:#929aab">{d.day}{marker}<small>—</small>{line}</span>'
                    continue
                style = f"q{colors[d]}" + (" under" if p <= budget else "")
                link = URL if manual else f"{URL}?refpage=form#dp_ymd={d:%Y%m%d}"
                out += f'<a class="{style}" title="{d} {note}" target="_blank" rel="noopener" href="{link}">{d.day}{marker}<small>{money(p)}</small>{line}</a>'
        return out + "</div></section>"

    st.markdown(
        '<div class="bay">' + panel(m) + panel(second) + "</div>",
        unsafe_allow_html=True,
    )
    st.subheader("連住實付試算")
    st.caption(
        "報價不保證符合優惠。以直接向指定飯店刷 Aspire 且符合條款為前提，預付或不可退款房價不適用。跨半年請按實際交易期間自行調整餘額。"
    )
    if offers:
        starts = sorted(d for _, d, _ in offers)
        arrival = st.selectbox(
            f"入住日期 · {n} 晚",
            starts,
            index=starts.index(offers[0][1]),
            format_func=str,
        )
        amount = total(shown, arrival, n)
        pay = net(amount, h, balance, usd, jpy)
        st.markdown(
            f"**{arrival:%m/%d} → {arrival + timedelta(days=n):%m/%d}**　¥{amount:,} ≈ NT${amount * jpy:,.0f}　｜　預估折抵 NT${amount * jpy - pay:,.0f}　｜　**實付約 NT${pay:,.0f}**"
        )
        if not eligible(h):
            st.caption("此館未列入指定名單，折抵為零。")
    else:
        arrival = best
with year_tab:
    ui.heatmap(rates, months, money, awards, colors, flags)
with watch_tab:
    ui.events(shown, flags, m, second, money)
with t1:
    compare_view(
        h, hotels, rates, m, second, n, balance, usd, jpy, load, today, manual, unit
    )
with t2:
    voucher(h, shown, awards, jpy, balance, usd)
with t3:
    log_view(h, arrival)


def value(d):
    return round(shown[d] * 10000 / awards[d], 2)


with points_tab:
    if not compare:
        st.info("請在側欄開啟點數比較。")
    if compare:
        match = sorted((d for d in shown if d in awards), key=lambda d: (-value(d), d))
        st.subheader("每萬點能換到多少房價？")
        if match:
            top = match[0]
            st.markdown(
                f"**{top:%m/%d}** 每萬點對應 **{money(value(top))}**，為畫面中 {len(match)} 筆可比較日期最高。"
            )
            st.caption(
                "每萬點價值＝當晚房價 ÷ 所需點數 × 10,000。未扣信用卡抵用額，未計入回饋或第五晚免費。"
            )
            st.dataframe(
                [
                    {
                        "入住日": str(d),
                        "每萬點價值": money(value(d)),
                        "每晚房價": money(shown[d]),
                        "所需點數": awards[d],
                        "點數來源": "手動" if d in overrides else "StayWithPoints",
                    }
                    for d in match
                ],
                hide_index=True,
            )
        else:
            st.caption("此區間尚無同時具備房價及點數的日期。")


def points_total(d):
    dates = [d + timedelta(days=k) for k in range(n)]
    return (
        f"{sum(awards[x] for x in dates):,}" if all(x in awards for x in dates) else "—"
    )


with calendar_tab:
    st.subheader(f"最便宜的 {n} 晚組合")
    st.caption(
        "只計算畫面內有完整報價的連續日期。各晚可能來自不同平台或房型，合計為估算。"
    )
    if offers:
        st.table(
            [
                {
                    "入住": str(d),
                    "退房": str(e),
                    "總額": money(p),
                    "平均每晚": money(p / n),
                    "預估實付 NT$": round(net(p, h, balance, usd, jpy)),
                    **({"逐晚點數加總": points_total(d)} if compare else {}),
                }
                for p, d, e in offers[:5]
            ]
        )
    else:
        st.info("連續報價不足，請縮短晚數或切換月份。")
    source = "手動" if manual else "Travelko"
    import io

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["飯店", "日期", "日圓", "現金來源", "點數", "點數來源", "每萬點價值（日圓）"]
    )
    for d in sorted(shown):
        origin = ("手動" if d in overrides else "StayWithPoints") if d in awards else ""
        writer.writerow(
            [
                h["name"],
                d,
                shown[d],
                source,
                awards.get(d, ""),
                origin,
                value(d) if d in awards else "",
            ]
        )
    body = buf.getvalue()
    st.download_button(
        "下載雙月 CSV",
        body.encode("utf-8-sig"),
        f"Japan-{h['name']}-{m}.csv",
        "text/csv",
    )
