from bilingual import T, english, region_name, holiday_labels
import calendar, statistics, csv
from html import escape
from pathlib import Path
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

import streamlit as st
from rates import BASE, fetch

st.set_page_config(page_title="Hilton Japan · V15", layout="wide")
from bilingual import initialize, exchange, EN_NAMES, share, shared_number

language_slot, link_slot = st.columns([1, 2])
with language_slot:
    initialize()
tz = ZoneInfo("Asia/Taipei")
today = datetime.now(ZoneInfo("Asia/Tokyo")).date()


@st.cache_data(
    ttl=3600,
    show_spinner=T(
        "正在讀取 Travelko 每晚房價…", "Loading nightly rates from Travelko…"
    ),
)
def load(code, expected):
    return fetch(code, expected), datetime.now(tz)


with Path(__file__).with_name("hotels.csv").open(encoding="utf-8-sig") as file:
    hotels = [
        h for h in csv.DictReader(file) if h["id"] != "5836" or today < date(2027, 1, 1)
    ]
for item in hotels:
    item["original"] = item["name"]
    item["name"] = T(item["name"], EN_NAMES.get(item["name"], item["name"]))
hotels.sort(key=lambda h: h["id"] != "33")
target = st.query_params.get("hotel", "")
if target:
    hotels.sort(key=lambda h: h["id"] != target)
import insights as ui
import standard as sr

st.markdown(
    ui.CSS + '<div class="heading">JAPAN　 /　 HOTEL CALENDAR　　 V15</div>',
    unsafe_allow_html=True,
)
st.title(T("日本 Hilton 房價月曆", "Hilton Japan rate calendar"))
areas = "北海道 東京 千葉 橫濱 小田原 輕井澤 伊豆 名古屋 高山 富山 三重 京都 大阪 神戶 白濱 廣島 福岡 長崎 沖繩".split()
from benefits import (
    eligible,
    LIST,
    AMEX,
    net,
    compare_view,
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
only = st.sidebar.checkbox(
    T(
        "只顯示 Aspire Resort Credit 指定飯店",
        "Only show Aspire Resort Credit properties",
    ),
    key="credit_only",
)
if only:
    hotels = [x for x in catalog if eligible(x)]


def area_label(region):
    group = [x for x in catalog if in_area(x, region)]
    return f"{region_name(region)} ｜ {sum(eligible(x) for x in group)}/{len(group)}"


st.sidebar.caption(
    T(
        f"[官方名單]({LIST}) · 2026/12/24 核對　[Amex 條款]({AMEX})",
        f"[Eligible hotels]({LIST}) · Checked Dec 24, 2026 · [Amex terms]({AMEX})",
    )
)
balance = st.sidebar.number_input(
    T(
        "假設可用resort額度（美元／半年）",
        "Available resort credit per half-year (USD)",
    ),
    0.0,
    200.0,
    shared_number("credit", 200.0, 0, 200),
    step=10.0,
    key="credit_balance",
)
usd, jpy, unit = exchange()
share()
st.sidebar.caption(
    T(
        "請填交易所屬半年的可用額度，試算不讀取信用卡帳戶。",
        "Enter the available credit for the transaction period. No card account is connected.",
    )
)
st.caption(
    T(
        "地區數字：Resort Credit 指定館數／總數　·　東京灣同列東京及千葉，All 只計一次。",
        "Region counts show eligible hotels / total hotels. Tokyo Bay appears under Tokyo and Chiba, but counts once under All.",
    )
)
a, b, c = st.columns([1.2, 1.3, 2])
area = a.selectbox(
    T("① 地區", "① Region"),
    ["All"] + areas,
    format_func={r: area_label(r) for r in ["All"] + areas}.__getitem__,
    key="region",
)
local = [x for x in hotels if in_area(x, area)]
if only and not local:
    count = sum(in_area(x, area) for x in catalog)
    b.selectbox(T("② 品牌或聯盟", "② Brand or collection"), ["All"], disabled=True)
    c.selectbox(
        T("③ 飯店（0 間）", "③ Hotel (0)"),
        [T("無符合條件的飯店", "No matching hotels")],
        disabled=True,
    )
    st.warning(
        T(
            f"{area}共收錄 {count} 間飯店，目前沒有列入 Aspire Resort Credit 指定名單的飯店。",
            f"None of the {count} hotels in {region_name(area)} are on the Aspire Resort Credit list.",
        )
    )
    st.button(
        T(
            f"取消 Resort Credit 篩選，查看{area}全部 {count} 間飯店",
            f"Clear filter and show all {count} hotels in {region_name(area)}",
        ),
        type="primary",
        on_click=clear_credit_filter,
    )
    st.stop()
if only:
    st.info(
        T(
            f"已套用 Resort Credit 篩選，{area if area != 'All' else '全日本'}有 {len(local)} 間指定飯店。",
            f"Resort Credit filter on · {len(local)} eligible in {region_name(area) if area != 'All' else 'Japan'}.",
        )
    )
brands = ["Hilton", "Conrad", "DoubleTree", "SLH"]
available = {h["brand"] for h in local}
brand = b.selectbox(
    T("② 品牌或聯盟", "② Brand or collection"),
    ["All"] + [x for x in brands if x in available] + sorted(available - set(brands)),
    key="brand_pick",
)
subset = [h for h in local if brand in ("All", h["brand"])]
choices = {h["original"] + " ｜ " + h["brand"]: h for h in subset}
h = choices[
    c.selectbox(
        T(f"③ 飯店（{len(choices)} 間）", f"③ Hotel ({len(choices)})"),
        list(choices),
        key="hotel_pick" + area + brand + str(only),
        format_func=lambda key: choices[key]["name"] + " ｜ " + choices[key]["brand"],
    )
]
code = h["id"]
with link_slot:
    from bilingual import copy_url

    copy_url(code)
st.subheader(h["name"])
st.caption(
    T(
        "✓ Resort Credit 指定飯店 · 交易資格另核",
        "✓ Listed resort · Check transaction eligibility",
    )
    if eligible(h)
    else T("未列入 Resort Credit 名單", "Not on the resort credit list")
)
if area == "東京" and code == "33":
    st.caption(
        T(
            "東京迪士尼周邊 · 實際地址在千葉縣浦安市",
            "Tokyo Disney Resort area · Urayasu, Chiba",
        )
    )
if code == "3849":
    st.warning(
        T(
            "資料來源只有名古屋觀光飯店全館底價，無法確認 ESPACIO 專屬房價。請勿當作 SLH 報價。",
            "Rates cover the entire Nagoya Kanko Hotel, not just the SLH ESPACIO rooms.",
        )
    )
if code == "5836":
    st.warning(
        T(
            "此館將於 2027/01/01 更換品牌，只顯示 2026 年底前的入住日。",
            "This hotel changes brands on Jan 1, 2027. Only 2026 stays are shown.",
        )
    )
if brand == "SLH" or h["brand"] == "SLH":
    st.caption(
        T(
            "SLH · Small Luxury Hotels of the World 合作飯店",
            "SLH · Small Luxury Hotels of the World partner",
        )
    )
clubs = {
    "小田原": "oimodgv-hilton-club-the-bay-forest-odawara",
    "京都": "itmmggv-hilton-grand-vacation-club-tradimo-kyoto-gojo",
    "沖繩": "okasogv-hilton-club-the-beach-resort-sesoko",
}
airline_url = "https://www.hilton.com/en/preferred-rates/airline-employee-rates/"
airline_link = (
    "["
    + T(
        "Hilton 航空同業優惠 (Hilton Airline Employee Rate)",
        "Hilton Airline Employee Rate",
    )
    + f"]({airline_url})"
)
if code:
    URL = BASE + code + "/"
    st.caption(
        T(
            f"{h['area']}　/　{h['source_name']}　·　Travelko 兩位成人每晚含稅參考價，非會員價或親子報價",
            f"{region_name(h['area'])} · Travelko nightly estimate for two adults including tax. Member and family rates may differ.",
        )
    )
    st.markdown(
        T(
            f"[查詢原始房價]({URL})　 · 　[Hilton 日本飯店](https://www.hilton.com/en/locations/japan/) · {airline_link}",
            f"[Check rate source]({URL}) · [Hilton Japan](https://www.hilton.com/en/locations/japan/) · {airline_link}",
        )
    )
else:
    st.markdown(airline_link)
    URL = "https://www.hilton.com/en/hotels/" + clubs[h["area"]] + "/"
    st.info(
        T(
            "此館未找到獨立的 Travelko 日曆。可在官網查價後貼上報價，產生月曆。",
            "No separate Travelko calendar. Enter rates from Hilton to build one.",
        )
    )
    st.link_button(T("開啟這間飯店的 Hilton 官網", "Open the hotel on Hilton"), URL)
if st.button(
    T("Standard 查房 · 本館月曆 / 同日跨館", "Standard check · Month / Across Japan"),
    key="open_standard",
    type="primary",
):
    st.session_state.finder_open = not st.session_state.get("finder_open", False)
if st.session_state.get("finder_open"):
    with st.container(border=True):
        sr.controls(h, catalog, today, load, usd, jpy, unit, balance)
notes, check_time, check_end = sr.context()
statuses = {
    d: sr.status(notes, h, d, check_time, check_end)
    for (k, d) in notes
    if k == sr.code(h)
}
manual = not code or st.sidebar.checkbox(
    T("改用手動報價", "Enter rates manually"), key="manual_mode"
)
if manual:
    data = st.text_area(
        T(
            "每行輸入入住日期、日圓房價（不含千分位）",
            "One date and price in JPY per line, without thousands separators",
        ),
        placeholder="2027-05-17,23000\n2027-05-18,21500",
        key="input" + h["original"],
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
        st.error(
            T(
                "請檢查重複日期或格式，範例 2027-05-17,23000",
                "Check for duplicate dates or invalid entries. Example 2027-05-17,23000",
            )
        )
        st.stop()
else:
    args = code, h["source_name"]
    if st.sidebar.button(T("重新查價", "Refresh prices"), use_container_width=True):
        load.clear(*args)
    cache = st.session_state.setdefault("last_good", {})
    try:
        rates, stamp = load(*args)
        cache[args] = (rates, stamp)
    except Exception:
        if args not in cache:
            st.error(
                T(
                    "無法核對飯店名稱或取得逐日價格，請開啟原始房價、稍後重試或改用側欄手動報價。",
                    "Could not verify this hotel or retrieve rates. Check the source, retry, or enter prices manually.",
                )
            )
            st.stop()
        rates, stamp = cache[args]
        st.warning(
            T(
                "更新失敗，以下保留本館上次查詢結果。",
                "Refresh failed. Showing the last rates for this hotel.",
            )
        )
    st.sidebar.caption(
        T(
            f"讀取時間（台灣） {stamp:%Y/%m/%d %H:%M} · 快取 1 小時",
            f"Retrieved {stamp:%Y/%m/%d %H:%M} Taipei time · Cached for 1 hour",
        )
    )
rates = {
    d: p for d, p in rates.items() if d >= today and (code != "5836" or d.year <= 2026)
}
if not manual:
    save(code, stamp, rates)
if not rates:
    st.warning(T("目前沒有未來報價。", "No upcoming rates found."))
    st.stop()
from rates import POINTS_URL, fetch_awards


@st.cache_data(
    ttl=3600,
    show_spinner=T("讀取 Hilton Honors 逐晚點數…", "Loading Hilton Honors points…"),
)
def cached_awards(slug):
    return fetch_awards(slug), datetime.now(tz)


slug = h["points_slug"]
awards = {}
overrides = {}
compare = st.sidebar.toggle(
    T("比較 Hilton Honors 點數", "Compare Hilton Honors points"),
    value=True,
    key="points_on",
)
if compare:
    if slug:
        st.sidebar.markdown(
            T(
                f"[查看 StayWithPoints 月曆]({POINTS_URL}{slug})",
                f"[StayWithPoints calendar]({POINTS_URL}{slug})",
            )
        )
        if st.sidebar.button(T("更新點數", "Refresh points")):
            cached_awards.clear(slug)
        try:
            awards, ts = cached_awards(slug)
            st.sidebar.caption(
                T(
                    f"點數讀取（台灣） {ts:%Y/%m/%d %H:%M}",
                    f"Points retrieved {ts:%Y/%m/%d %H:%M} Taipei time",
                )
            )
            if not awards:
                st.info(
                    T(
                        "此館目前查不到逐晚點數，仍可在下方貼入官網報價。",
                        "No nightly award rates found. Enter points below.",
                    )
                )
        except Exception:
            st.warning(
                T(
                    "點數來源暫時無法讀取，可手動補入。現金月曆仍可使用。",
                    "Points unavailable. Cash rates are still available.",
                )
            )
    else:
        st.info(
            T(
                "此館尚無自動點數來源，可貼上 Hilton 官網的逐晚點數。",
                "No automatic points feed for this hotel. Enter award rates from Hilton.",
            )
        )
    with st.expander(
        T(
            "補入或修正點數 · 同一天以手動資料優先",
            "Add or correct points · Manual values take priority",
        )
    ):
        pasted = st.text_area(
            T(
                "每行填入住日期及點數，用逗號分隔。清空可恢復來源值。",
                "One date and points amount per line, separated by a comma. Clear to reset.",
            ),
            placeholder="2027-01-17,51000",
            key="pts" + h["original"],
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
                st.warning(
                    T(
                        f"第 {idx} 行格式錯誤或日期重複，已略過。",
                        f"Skipped line {idx} due to a duplicate date or invalid entry.",
                    )
                )
        awards = {**awards, **overrides}
    st.sidebar.caption(
        T(
            "點數與現金可能對應不同房型，請在 Hilton 核對。",
            "Cash and points may cover different room types. Confirm with Hilton.",
        )
    )
months = sorted({d.replace(day=1) for d in rates})


def move(step):
    st.session_state.month = months[months.index(st.session_state.month) + step]


if st.session_state.get("month") not in months:
    st.session_state.month = months[0]
i = months.index(st.session_state.month)
m = months[i]
second = (m.replace(day=28) + timedelta(days=4)).replace(day=1)
shown = {d: p for d, p in rates.items() if d.replace(day=1) in (m, second)}
n = st.sidebar.slider(T("連住晚數", "Nights"), 1, 7, 2, key="stay_length")
budget = st.sidebar.number_input(
    T("每晚預算（日圓）", "Nightly budget (JPY)"),
    0,
    1000000,
    25000,
    1000,
    key="limit_yen",
)

fx = {"日圓": 1, "新台幣": jpy, "美元": jpy / usd}[unit]


def money(p):
    return {"日圓": "¥", "新台幣": "NT$", "美元": "US$"}[unit] + (
        f"{p * fx:,.2f}" if unit == "美元" else f"{p * fx:,.0f}"
    )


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
        T("房價月曆", "Calendar"),
        T("全年熱力圖", "Year view"),
        T("假日與異常", "Holidays & outliers"),
        T("三館比價", "Compare hotels"),
        T("點數價值", "Points value"),
        T("免費住宿券", "Free night"),
        T("房價歷史", "Price history"),
    ]
)
with calendar_tab:
    x, y, z = st.columns([1, 4, 1])
    x.button(T("‹ 上月", "‹ Prev"), disabled=i == 0, on_click=move, args=(-1,))
    y.selectbox(
        T("起始月份", "Starting month"),
        months,
        format_func=lambda m, fmt=T("%Y 年 %m 月", "%b %Y"): m.strftime(fmt),
        key="month",
        label_visibility="collapsed",
    )
    z.button(
        T("下月 ›", "Next ›"), disabled=i == len(months) - 1, on_click=move, args=(1,)
    )
    a, b, c = st.columns(3)
    a.metric(
        T(f"單晚最低 · {best:%m/%d}", f"Lowest night · {best:%m/%d}"),
        money(shown[best]),
    )
    b.metric(
        T("每晚中位數", "Median nightly rate"), money(statistics.median(shown.values()))
    )
    c.metric(
        T(f"最低連住 {n} 晚", f"Lowest total · {n} night(s)"),
        money(offers[0][0]) if offers else "—",
    )
    iso = {"日圓": "JPY", "新台幣": "TWD", "美元": "USD"}[unit]
    caption = T(f"每晚房價（{iso}）", f"Nightly rate ({iso})")
    if compare:
        caption += T("，下排為點數", " · Points below")
    st.caption(
        caption
        + T(
            "　·　綠色偏低，橘紅偏高　·　藍底線為預算內　·　— 缺資料　·　假期及房價異常請見「假日與異常」",
            " · Green = lower · Orange = higher · Blue underline = within budget · — = no data · See Holidays & outliers for details",
        )
    )

    if statuses:
        st.caption(
            T(
                "自行核對紀錄　✓ Standard　× 未見 Standard　? 需重查　空白不代表無房",
                "Your checks · ✓ Standard · × No Standard seen · ? Recheck · Blank does not mean sold out",
            )
        )
        st.markdown(
            """<style>
.bay .days a,.bay .days .missing{position:relative}
.bay .days small[class^=sr-]{position:absolute;right:1px;top:1px;width:1.2em;border-radius:50%;font:bold clamp(8px,2.2cqw,12px)/1.2 sans-serif;background:white;color:#715600}
.bay .days small.sr-standard{background:#06443d;color:white;outline:1px solid white}
.bay .days small.sr-no{background:#842327;color:white}
</style>""",
            unsafe_allow_html=True,
        )

    def panel(month):
        out = T(
            f'<section><h3>{month:%Y 年 %m 月}</h3><div class="days">',
            f'<section><h3>{month:%B %Y}</h3><div class="days">',
        )
        out += "".join(
            f"<b>{w}</b>"
            for w in T(
                "日一二三四五六", ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
            )
        )
        for week in calendar.Calendar(6).monthdatescalendar(month.year, month.month):
            for d in week:
                if d.month != month.month:
                    out += "<span></span>"
                    continue
                note = [str(d), *holiday_labels(ui.DAYS.get(d, []))]
                if d in flags:
                    note.append(
                        T(
                            f"同星期差異 {flags[d][1]:+.0%}",
                            f"{flags[d][1]:+.0%} vs. same weekday",
                        )
                    )
                state = statuses.get(d)
                if state:
                    note.append(sr.labels()[state])
                title = escape(" · ".join(note), quote=True)
                number = f'<time datetime="{d}">{d.day}</time>'
                if d < today:
                    out += f'<span class="past" title="{title}">{number}</span>'
                    continue
                p = shown.get(d)
                price = money(p) if p else "—"
                prefix = {"JPY": "¥", "TWD": "NT$", "USD": "US$"}[iso] if p else ""
                amount = price.removeprefix(prefix)
                cash = f'<small class="cash"><i>{prefix}</i>{amount}</small>'
                line = ""
                if compare:
                    pts = f"{awards[d]:,}" if d in awards else "—"
                    suffix = "<i> pts</i>" if d in awards else ""
                    line = f'<small class="points">{pts}{suffix}</small>'
                marker = ""
                if state in ("premium", "sold"):
                    state = "no"
                if state in ("standard", "no", "stale"):
                    icon = {"standard": "✓", "no": "×", "stale": "?"}[state]
                    marker = f'<small class="sr-{state}">{icon}</small>'
                content = number + cash + line + marker
                if not p:
                    out += f'<span class="missing" title="{title}">{content}</span>'
                    continue
                style = f"q{colors[d]}" + (" under" if p <= budget else "")
                link = URL if manual else f"{URL}?refpage=form#dp_ymd={d:%Y%m%d}"
                out += f'<a class="{style}" title="{title}" target="_blank" rel="noopener" href="{link}">{content}</a>'
        return out + "</div></section>"

    st.markdown(
        '<div class="bay">' + panel(m) + panel(second) + "</div>",
        unsafe_allow_html=True,
    )
    st.subheader(T("連住實付試算", "Estimated cost after credit"))
    st.caption(
        T(
            "報價不保證符合優惠。以直接向指定飯店刷 Aspire 且符合條款為前提，預付或不可退款房價不適用。跨半年請按實際交易期間自行調整餘額。",
            "Assumes an eligible direct charge to your Aspire card. Advance purchase and nonrefundable rates are excluded. Use the balance for the transaction period.",
        )
    )
    if offers:
        starts = sorted(d for _, d, _ in offers)
        arrival = st.selectbox(
            T(f"入住日期 · {n} 晚", f"Check-in · {n} night(s)"),
            starts,
            index=starts.index(offers[0][1]),
            format_func=str,
        )
        amount = total(shown, arrival, n)
        pay = net(amount, h, balance, usd, jpy)
        st.text(
            f"{arrival:%m/%d} → {arrival + timedelta(days=n):%m/%d}  ·  {T('原價', 'Total')} {money(amount)}   |   {T('預估折抵', 'Credit')} {money(amount - pay / jpy)}   |   {T('預估實付', 'After credit')} {money(pay / jpy)}"
        )
        if not eligible(h):
            st.caption(
                T(
                    "此館未列入指定名單，折抵為零。",
                    "No resort credit applied for this hotel.",
                )
            )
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
    sr.verified(h, rates, awards, jpy, balance, usd, money)
with t3:
    log_view(h, arrival, money, fx, st.session_state.currency)


def value(d):
    return round(shown[d] * 10000 / awards[d], 2)


with points_tab:
    if not compare:
        st.info(
            T("請在側欄開啟點數比較。", "Turn on points comparison in the sidebar.")
        )
    if compare:
        match = sorted((d for d in shown if d in awards), key=lambda d: (-value(d), d))
        st.subheader(T("每萬點能換到多少房價？", "Value per 10,000 points"))
        if match:
            top = match[0]
            st.markdown(
                T(
                    f"**{top:%m/%d}** 每萬點對應 **{money(value(top))}**，為畫面中 {len(match)} 筆可比較日期最高。",
                    f"**{top:%m/%d}** offers **{money(value(top))}** per 10,000 points, the highest of {len(match)} comparable nights.",
                )
            )
            st.caption(
                T(
                    "每萬點價值＝當晚房價 ÷ 所需點數 × 10,000。未扣信用卡抵用額，未計入回饋或第五晚免費。",
                    "Nightly price divided by points × 10,000. Excludes card credits, rewards earned and the fifth-night benefit.",
                )
            )
            st.dataframe(
                [
                    {
                        T("入住日", "Check-in"): str(d),
                        T("每萬點價值", "Value / 10k pts"): money(value(d)),
                        T("每晚房價", "Nightly rate"): money(shown[d]),
                        T("所需點數", "Points"): awards[d],
                        T("點數來源", "Points source"): (
                            T("手動", "Manual") if d in overrides else "StayWithPoints"
                        ),
                    }
                    for d in match
                ],
                hide_index=True,
            )
        else:
            st.caption(
                T(
                    "此區間尚無同時具備房價及點數的日期。",
                    "No dates with both cash and award rates.",
                )
            )


def points_total(d):
    dates = [d + timedelta(days=k) for k in range(n)]
    return (
        f"{sum(awards[x] for x in dates):,}" if all(x in awards for x in dates) else "—"
    )


with calendar_tab:
    st.subheader(T(f"最便宜的 {n} 晚組合", f"Lowest totals for {n} night(s)"))
    st.caption(
        T(
            "只計算畫面內有完整報價的連續日期。各晚可能來自不同平台或房型，合計為估算。",
            "Only complete stays in these two months are included. Nightly prices may come from different vendors or room types.",
        )
    )
    if offers:
        st.table(
            [
                {
                    T("入住", "Check-in"): str(d),
                    T("退房", "Check-out"): str(e),
                    T("總額", "Total"): money(p),
                    T("平均每晚", "Avg / night"): money(p / n),
                    T("預估實付", "After credit"): money(
                        net(p, h, balance, usd, jpy) / jpy
                    ),
                    **(
                        {T("逐晚點數加總", "Points total"): points_total(d)}
                        if compare
                        else {}
                    ),
                }
                for p, d, e in offers[:5]
            ]
        )
    else:
        st.info(
            T(
                "連續報價不足，請縮短晚數或切換月份。",
                "Not enough consecutive rates. Shorten the stay or change months.",
            )
        )
    source = T("手動", "Manual") if manual else "Travelko"
    import io

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            T("飯店", "Hotel"),
            T("日期", "Date"),
            T("日圓", "JPY"),
            T("現金來源", "Cash source"),
            T("點數", "Points"),
            T("點數來源", "Points source"),
            T("每萬點價值（日圓）", "Value per 10k points (JPY)"),
            T("顯示幣別", "Currency"),
            T("換算每晚", "Converted nightly rate"),
        ]
    )
    for d in sorted(shown):
        origin = (
            (T("手動", "Manual") if d in overrides else "StayWithPoints")
            if d in awards
            else ""
        )
        writer.writerow(
            [
                h["name"],
                d,
                shown[d],
                source,
                awards.get(d, ""),
                origin,
                value(d) if d in awards else "",
                st.session_state.currency,
                round(shown[d] * fx, 2),
            ]
        )
    body = buf.getvalue()
    st.download_button(
        T("下載雙月 CSV", "Download two-month CSV"),
        body.encode("utf-8-sig"),
        f"Japan-{h['name']}-{m}.csv",
        "text/csv",
    )
