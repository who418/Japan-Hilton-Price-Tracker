PROPERTIES = {
    "二世谷希爾頓": "ctsnvhi-hilton-niseko-village",
    "二世谷 Hinode Hills": "ctshnqq-hinode-hills-niseko-village",
    "二世谷 The Green Leaf": "ctsglup-the-green-leaf-niseko-village",
    "東京康萊德": "tyocici-conrad-tokyo",
    "東京希爾頓（新宿）": "tyohitw-hilton-tokyo",
    "東京台場希爾頓": "tyotohi-hilton-tokyo-odaiba",
    "東京灣希爾頓（舞濱）": "tyotbtw-hilton-tokyo-bay",
    "成田希爾頓": "nrthihi-hilton-tokyo-narita-airport",
    "橫濱希爾頓": "hndhihi-hilton-yokohama",
    "小田原希爾頓溫泉度假村": "tyoodhi-hilton-odawara-resort-and-spa",
    "東京有明希爾頓逸林": "tyoardi-doubletree-tokyo-ariake",
    "橫濱港未來希爾頓花園": "hndmigi-hilton-garden-inn-yokohama-minatomirai",
    "舊輕井澤 KIKYO": "mmjkzqq-kyukaruizawa-kikyo",
    "名古屋希爾頓": "naghitw-hilton-nagoya",
    "富山希爾頓逸林": "toyshdi-doubletree-toyama",
    "大阪華爾道夫": "osawawa-waldorf-astoria-osaka",
    "ROKU KYOTO": "itmolol-roku-kyoto",
    "大阪康萊德": "osacici-conrad-osaka",
    "大阪梅田 Canopy": "osapypy-canopy-osaka-umeda",
    "大阪希爾頓": "osahitw-hilton-osaka",
    "京都希爾頓": "itmhihi-hilton-kyoto",
    "大阪城希爾頓逸林": "osaocdi-doubletree-osaka-castle",
    "京都站希爾頓逸林": "itmksdi-doubletree-kyoto-station",
    "京都東山希爾頓逸林": "itmhadi-doubletree-kyoto-higashiyama",
    "京都四條烏丸希爾頓花園": "itmkygi-hilton-garden-inn-kyoto-shijo-karasuma",
    "廣島希爾頓": "hijshhi-hilton-hiroshima",
    "福岡海鷹希爾頓": "fukhihi-hilton-fukuoka-sea-hawk",
    "長崎希爾頓": "ngsjphi-hilton-nagasaki",
    "宮古島 Canopy 度假村": "okapypy-canopy-okinawa-miyako-island-resort",
    "沖繩北谷希爾頓度假村": "okaochi-hilton-okinawa-chatan-resort",
    "沖繩瀨底希爾頓度假村": "okasehi-hilton-okinawa-sesoko-resort",
    "沖繩宮古島希爾頓度假村": "okamihi-hilton-okinawa-miyako-island-resort",
    "那霸希爾頓逸林": "okanadi-doubletree-naha",
    "那霸首里城希爾頓逸林（至 2026/12）": "okanjdi-doubletree-naha-shuri-castle",
    "沖繩北谷希爾頓逸林度假村": "okadidi-doubletree-okinawa-chatan-resort",
    "名古屋康萊德": "ngocici-conrad-nagoya",
    "Cuvée J2 Hôtel Osaka by Onko Chishin": "itmcjlx-cuvee-j2-hotel-osaka-by-onko-chishin",
    "FAUCHON L’Hotel Kyoto": "itmfklx-fauchon-lhotel-kyoto",
    "Five Spring Resort The Shirahama": "shmfslx-five-spring-resort-the-shirahama",
    "長樂館 Hotel Chourakukan": "itmhclx-hotel-chourakukan",
    "神戶港灣 La Suite": "ukblslx-hotel-la-suite-kobe-harborland",
    "川奈飯店 Kawana Hotel": "hndkhlx-kawana-hotel-and-golf-course",
    "名古屋觀光飯店 ESPACIO（全館參考價）": "nkmnklx-nagoya-kanko-hotel-espacio",
    "志摩觀光飯店 The Bay Suites": "ngosklx-shima-kanko-hotel-the-bay-suites",
    "SOWAKA": "kixsklx-sowaka",
    "高輪花香路": "nrtthlx-takanawa-hanakohro",
    "東京車站飯店": "hndtslx-the-tokyo-station-hotel",
    "The Tower Hotel Nagoya": "ngothlx-the-tower-hotel-nagoya",
    "高山希爾頓度假村": "toytahi-hilton-takayama-resort",
    "東京雅敘園": "tyoolol-gajoen-tokyo",
    "Hilton Club The Bay Forest Odawara": "oimodgv-hilton-club-the-bay-forest-odawara",
    "Hilton Grand Vacations Club Tradimo Kyoto Gojo": "itmmggv-hilton-grand-vacation-club-tradimo-kyoto-gojo",
    "Hilton Club The Beach Resort Sesoko": "okasogv-hilton-club-the-beach-resort-sesoko",
}

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import urlencode
import json
import calendar
import streamlit as st
from bilingual import T, EN_NAMES, region_name
from benefits import net, FREE

TZ = ZoneInfo("Asia/Taipei")
DAY = timedelta(days=1)


def code(h):
    return PROPERTIES[h["original"]][:7].upper()


def homepage(h):
    return "https://www.hilton.com/en/hotels/" + PROPERTIES[h["original"]] + "/"


def link(h, day):
    return "https://www.hilton.com/en/book/reservation/flexibledates/?" + urlencode(
        {
            "ctyhocn": code(h),
            "arrivalDate": day,
            "departureDate": day + DAY,
            "redeemPts": "true",
            "room1NumAdults": 2,
            "room1NumChildren": 0,
        }
    )


def valid(h, day, expiry):
    return (
        h["brand"] != "Hilton Grand Vacations"
        and (h["id"] != "5836" or day.year <= 2026)
        and (not expiry or day + DAY <= expiry)
    )


def status(book, h, d, now, expiry):
    if not valid(h, d, expiry):
        return "excluded"
    item = book.get((code(h), d))
    if not item:
        return "unknown"
    kind, checked = item
    if not timedelta(0) <= now - checked < DAY:
        return "stale"
    return kind


def labels():
    return {
        "standard": T("已核對 Standard", "Standard checked"),
        "premium": "Premium",
        "sold": "Sold out",
        "no": T("未見 Standard", "No Standard seen"),
        "unknown": T("未核對", "Unknown"),
        "excluded": T("不列入", "Excluded"),
        "stale": T("需重查", "Recheck"),
    }


def export_notes(book):
    return json.dumps(
        [
            [hotel, d.isoformat(), kind, ts.isoformat()]
            for (hotel, d), (kind, ts) in sorted(book.items())
        ]
    )


def read_notes(data, now):
    if len(data) > 2000000:
        raise ValueError
    rows = json.loads(data)
    allowed = {slug[:7].upper() for slug in PROPERTIES.values()}
    out = {}
    if not isinstance(rows, list):
        raise ValueError
    for hotel, day, kind, stamp in rows:
        d = date.fromisoformat(day)
        ts = datetime.fromisoformat(stamp)
        if (
            hotel not in allowed
            or kind not in ("standard", "no", "premium", "sold")
            or ts.tzinfo is None
            or ts > now
            or (hotel, d) in out
        ):
            raise ValueError
        out[hotel, d] = (kind, ts.astimezone(TZ))
    return out


def change_note(hotel, days, kind):
    book = st.session_state.standard_notes
    now = datetime.now(TZ)
    for d in days:
        if kind == "unknown":
            book.pop((hotel, d), None)
        else:
            book[hotel, d] = (kind, now)


def context():
    s = st.session_state
    return s.setdefault("standard_notes", {}), datetime.now(TZ), s.get("fnr_end")


def name(h):
    return T(h["original"], EN_NAMES.get(h["original"], h["original"]))


def controls(h, catalog, today, load, usd, jpy, unit, balance):
    s = st.session_state
    book, now, _ = context()
    st.subheader(
        T("Standard Room Reward｜單晚核對", "Standard Room Reward · One night")
    )
    st.caption(
        T(
            "免費版 · 每房 2 位成人。開啟 Hilton，確認飯店、日期及 Use Points。請以房型頁的 Standard Room Reward 為準。未核對一律保留為未知。",
            "Free workflow · 2 adults. Check the hotel, dates and Use Points on Hilton. Verify Standard Room Reward on the room page. Unchecked dates stay unknown.",
        )
    )
    a, b = st.columns(2)
    day = a.date_input(
        T("入住日", "Check-in"), min_value=today, value=today, key="fnr_day"
    )
    end = b.date_input(
        T("券到期日（最晚退房，可留空）", "Expiry · latest checkout (optional)"),
        value=s.get("fnr_end"),
        key="fnr_input",
    )
    s.fnr_end = end
    if end and day + DAY > end:
        st.warning(T("這晚退房已超過券效期。", "Checkout is after expiry."))
    a, b = st.columns(2)
    a.link_button(
        T("開啟本館 Hilton 點數月曆 ↗", "Hilton points calendar ↗"),
        link(h, day),
        type="primary",
    )
    b.link_button(T("本館官網備用入口 ↗", "Hotel website ↗"), homepage(h))
    st.caption(
        T(
            "若日期未帶入，請在官網選 Use Points → Edit Stay → Shop by Price，再開啟該晚核對。只見 Premium 才記為未見 Standard，頁面載入失敗請保留未核對。",
            "If dates reset, use Use Points → Edit Stay → Shop by Price and check the night. Leave errors unknown. Mark Premium-only results as no Standard seen.",
        )
    )
    single, capture, group, backup = st.tabs(
        [
            T("本館整月", "One hotel"),
            T("截圖辨識", "Screenshot OCR"),
            T("同日跨館", "Across Japan"),
            T("儲存紀錄", "Save notes"),
        ]
    )
    mapping = labels()
    with capture:
        from calendar_ocr import review

        review(h, day, end, today)
    with single:
        ds = [
            day.replace(day=i)
            for i in range(1, calendar.monthrange(day.year, day.month)[1] + 1)
        ]
        ds = [d for d in ds if d >= today and valid(h, d, end)]
        if ds:
            monthly(h, day, ds, book, now, end)
            picks = st.multiselect(
                T(
                    "一次核對多晚（留空只更新所選入住日）",
                    "Select multiple nights or leave empty for check-in only",
                ),
                ds,
                format_func=str,
                key=f"pick_{code(h)}_{day}_{end}",
            )
            selected = picks or ([day] if day in ds else [])
            st.write(f"**{name(h)}** · {day} · {mapping[status(book,h,day,now,end)]}")
            for col, k in zip(st.columns(3), ("standard", "no", "unknown")):
                col.button(
                    {
                        "standard": T("✓ 有 Standard", "✓ Standard"),
                        "premium": "Premium",
                        "sold": "Sold out",
                        "no": T("未見 Standard", "No Standard seen"),
                        "unknown": T("清除所選", "Clear selected"),
                    }[k],
                    key="set_" + k,
                    on_click=change_note,
                    args=(code(h), selected, k),
                    disabled=not selected,
                )
            st.caption(
                T(
                    "核對後 24 小時改列「需重查」。時間為台灣時間。",
                    "Recheck after 24 hours. Times shown in Taipei.",
                )
            )
            st.dataframe(
                [
                    {
                        T("入住", "Date"): str(d),
                        T("紀錄", "Status"): mapping[status(book, h, d, now, end)],
                        T("核對時間", "Checked"): stamp(book, h, d),
                        "Hilton": link(h, d),
                    }
                    for d in ds
                ],
                column_config={
                    "Hilton": st.column_config.LinkColumn(
                        "Hilton", display_text=T("核對 ↗", "Check ↗")
                    )
                },
                hide_index=True,
                height=245,
            )
        else:
            st.info(
                T(
                    "此館或本月無適用日期。",
                    "No eligible dates for this hotel or month.",
                )
            )
    with group:
        st.caption(
            T(
                "範圍為 App 全部收錄飯店，獨立於上方篩選。開啟各館連結後，在下方批次核對同一天的多間飯店。",
                "All listed hotels, independent of the main filters. Open each link, then mark multiple hotels at once.",
            )
        )
        pool = {code(x): x for x in catalog if valid(x, day, end)}
        if pool:
            lookup = {k: name(v) for k, v in pool.items()}
            picks = st.multiselect(
                T("選取已查過的飯店", "Hotels you checked"),
                list(pool),
                format_func=lookup.get,
                key=f"group_{day}_{end}",
            )
            for col, k in zip(st.columns(3), ("standard", "no", "unknown")):
                col.button(
                    mapping[k] if k != "unknown" else T("清除所選", "Clear selected"),
                    key="group_" + k,
                    disabled=not picks,
                    on_click=mark_group,
                    args=(picks, day, k),
                )
            matches = [
                x for x in pool.values() if status(book, x, day, now, end) == "standard"
            ]
            st.write(
                T(
                    f"已核對 Standard **{len(matches)}** 間 · 可查 {len(pool)} 間",
                    f"**{len(matches)}** Standard checked · {len(pool)} in scope",
                )
            )
            only = st.checkbox(
                T("只看已核對 Standard", "Only checked Standard"), key="checked_only"
            )
            quotes = s.setdefault("fnr_quotes", {})
            if st.button(
                T("查已核對館別的現金價", "Fetch cash rates for checked hotels"),
                disabled=not matches,
            ):
                with st.spinner(T("查詢 Travelko…", "Checking Travelko…")):
                    for x in matches:
                        if x["id"] and x["id"] != "3849":
                            try:
                                prices, ts = load(x["id"], x["source_name"])
                                quotes[code(x), day] = (prices.get(day), ts)
                            except Exception:
                                quotes.pop((code(x), day), None)
            rows = []
            for x in (matches if only else pool.values()):
                kind = status(book, x, day, now, end)
                p, ts = quotes.get((code(x), day), (None, None))
                if kind != "standard" or not ts or now - ts > timedelta(hours=1):
                    p = None
                saved = net(p, x, balance, usd, jpy) / jpy if p else None
                rows.append(
                    (
                        kind != "standard",
                        -(saved or 0),
                        {
                            T("飯店", "Hotel"): name(x),
                            T("地區", "Area"): region_name(x["area"]),
                            T("狀態", "Status"): mapping[kind],
                            T("單晚原價", "Cash"): cash(p, usd, jpy, unit),
                            T("預估淨節省", "Est. savings"): cash(
                                saved, usd, jpy, unit
                            ),
                            T("核對時間", "Checked"): stamp(book, x, day),
                            "Hilton": link(x, day),
                            T("備用", "Website"): homepage(x),
                        },
                    )
                )
            if rows:
                st.dataframe(
                    [r[2] for r in sorted(rows, key=lambda r: r[:2])],
                    hide_index=True,
                    column_config={
                        k: st.column_config.LinkColumn(
                            k, display_text=T("開啟 ↗", "Open ↗")
                        )
                        for k in ("Hilton", T("備用", "Website"))
                    },
                )
            st.caption(
                T(
                    "依預估淨節省排序。— 表示未查價或無資料。Travelko 兩人參考價，非 Hilton 保證報價。淨節省扣除假設可用的 Resort Credit。",
                    "Sorted by estimated savings after assumed resort credit. — means not checked or unavailable. Travelko rates for two are estimates.",
                )
            )
    with backup:
        st.caption(
            T(
                "紀錄僅保存在此工作階段。離開前請下載，下次匯入時保留原核對時間。",
                "Notes last for this session. Download before leaving. Import preserves timestamps.",
            )
        )
        st.download_button(
            T("下載核對紀錄", "Download notes"),
            export_notes(book),
            "hilton-checks.json",
            "application/json",
            disabled=not book,
        )
        f = st.file_uploader(
            T("匯入本程式的核對紀錄", "Import saved notes"), type="json"
        )
        if st.button(T("合併較新紀錄", "Merge newer entries"), disabled=f is None):
            try:
                new = read_notes(f.getvalue(), now)
            except (
                TypeError,
                ValueError,
                AttributeError,
                OverflowError,
                RecursionError,
            ):
                st.error(T("檔案格式不符，紀錄未更動。", "Invalid file. No changes."))
            else:
                for k, v in new.items():
                    if k not in book or v[1] > book[k][1]:
                        book[k] = v
                st.rerun()


def mark_group(keys, d, kind):
    for k in keys:
        change_note(k, [d], kind)


def stamp(book, h, d):
    item = book.get((code(h), d))
    return item[1].strftime("%Y-%m-%d %H:%M") if item else "—"


def cash(p, usd, jpy, unit):
    if p is None:
        return "—"
    if unit == "美元":
        return f"US${p*jpy/usd:,.2f}"
    return f"NT${p*jpy:,.0f}" if unit == "新台幣" else f"¥{p:,.0f}"


def verified(h, rates, awards, jpy, balance, usd, money):
    book, now, end = context()
    st.subheader(T("本館已核對 Standard 的住宿日", "Checked Standard nights"))
    st.markdown(
        T(
            f"[Hilton 免費券條款及排除名單]({FREE})",
            f"[Hilton terms and exclusions]({FREE})",
        )
    )
    st.caption(
        T(
            "只列 24 小時內自行核對且退房未超過券效期的單晚。未設定到期日則不限制。訂房前仍須向 Hilton 確認。",
            "Only nights checked in the last 24 hours within your optional expiry. Confirm availability and eligibility with Hilton.",
        )
    )
    selected = [d for d in rates if status(book, h, d, now, end) == "standard"]
    if not selected:
        st.info(
            T(
                "目前無符合條件且有房價的日期。請開啟上方「Standard 查房」核對。",
                "No checked matches with prices. Open Standard check above.",
            )
        )
        return
    rows = []
    for d in sorted(selected, key=lambda d: -rates[d]):
        p = rates[d] if h["id"] != "3849" else None
        rows.append(
            {
                T("入住", "Check-in"): str(d),
                T("單晚原價", "Cash"): money(p) if p else "—",
                T("預估淨節省", "Est. savings"): (
                    money(net(p, h, balance, usd, jpy) / jpy) if p else "—"
                ),
                T("參考點數", "Reference points"): (
                    f"{awards[d]:,}" if d in awards else "—"
                ),
                T("核對時間", "Checked"): stamp(book, h, d),
                "Hilton": link(h, d),
            }
        )
    st.dataframe(
        rows,
        hide_index=True,
        column_config={
            "Hilton": st.column_config.LinkColumn(
                "Hilton", display_text=T("重查 ↗", "Recheck ↗")
            )
        },
    )
    st.caption(
        T(
            "現金、點數與標準房可能不同房型。每晚獨立試算，不可累加折抵。",
            "Rates and points may differ by room. Each night estimates credit independently.",
        )
    )


def monthly(h, day, ds, book, now, end):
    from html import escape

    out = """<style>
.sr-grid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;text-align:center;max-width:720px;margin:8px auto}
.sr-grid a,.sr-grid span{padding:7px 0;border-radius:8px;line-height:1.5;font-size:15px}
.sr-grid a{color:#183947!important;background:#edf2f6;font-weight:600;text-decoration:none}
.sr-grid a.standard{background:#096d60;color:white!important}
.sr-grid a.premium,.sr-grid a.sold,.sr-grid a.no{background:#ffe1d8;color:#802e22!important}
.sr-grid a.stale{background:#ffe9aa;color:#69430a!important}
.sr-grid a:hover,.sr-grid a:focus{outline:2px solid #2075dc}
.sr-grid span{opacity:0.45}
.sr-grid b{font-size:12px}
</style>"""
    out += f'<div style="text-align:center;font-weight:600">{day:%Y / %m}</div><div class="sr-grid">'
    out += "".join(
        f"<b>{x}</b>"
        for x in T("日一二三四五六", "Sun Mon Tue Wed Thu Fri Sat".split())
    )
    for week in calendar.Calendar(6).monthdatescalendar(day.year, day.month):
        for d in week:
            if d not in ds:
                out += f'<span>{d.day if d.month==day.month else ""}</span>'
                continue
            k = status(book, h, d, now, end)
            desc = escape(f"{d} · {labels()[k]} · {stamp(book,h,d)}")
            out += f'<a class="{k}" aria-label="{desc}" title="{desc}" href="{escape(link(h,d))}" target="_blank" rel="noopener noreferrer">{d.day}</a>'
    st.markdown(out + "</div>", unsafe_allow_html=True)
    st.caption(
        T(
            "點日期開啟 Hilton，不會自動標記。綠色已核對 Standard，橘紅未見 Standard，黃色需重查，灰色未核對。",
            "Click a day to open Hilton. Green = checked Standard, coral = none seen, amber = recheck, gray = unknown. Mark your findings below.",
        )
    )
