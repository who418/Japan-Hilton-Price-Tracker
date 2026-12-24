from bilingual import T, english, region_name, holiday_labels
import calendar, statistics
from datetime import date, timedelta
import streamlit as st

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
    st.subheader(T("全年房價分布", "Annual price map"))
    st.caption(
        T(
            "每格代表一天。顏色依這家飯店所有已取得的未來房價分組。灰色缺價，滑鼠移至日期可看明細。",
            "Each square is one night. Colors rank all upcoming prices at this property. Gray means no rate. Hover for details.",
        )
    )
    st.markdown(
        '<div class="heatlegend">'
        + "".join(
            f'<span class="q{i}">{x}</span>'
            for i, x in enumerate(
                [
                    T("最低 10%", "Lowest 10%"),
                    "10–30%",
                    T("中間 40%", "Middle 40%"),
                    "70–90%",
                    T("最高 10%", "Highest 10%"),
                ]
            )
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    years = sorted({m.year for m in months})
    year = st.radio(
        T("報價年度", "Year"),
        years,
        index=years.index(max(years, key=lambda y: sum(d.year == y for d in rates))),
        horizontal=True,
    )
    if year:
        st.markdown(T(f"**{year} 年**", f"**{year}**"))
        markup = T(
            '<div class="scroll"><div class="heat"><strong>日期</strong>',
            '<div class="scroll"><div class="heat"><strong>Day</strong>',
        ) + "".join(f"<b>{d}</b>" for d in range(1, 32))
        summary = []
        for k in range(1, 13):
            m = date(year, k, 1)
            markup += T(
                f"<strong>{k}月</strong>", f"<strong>{calendar.month_abbr[k]}</strong>"
            )
            ds = []
            for i in range(1, 32):
                if i > calendar.monthrange(year, k)[1]:
                    markup += "<i></i>"
                    continue
                d = date(year, k, i)
                title = f"{d} · " + " ".join(holiday_labels(DAYS.get(d, [])))
                if d not in rates:
                    markup += T(
                        f'<i class="empty" title="{title} 無報價"></i>',
                        f'<i class="empty" title="{title} No price"></i>',
                    )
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
                        T("月份", "Month"): T(
                            f"{k:02d} 月", f"{calendar.month_abbr[k]}"
                        ),
                        T("報價天數", "Nights priced"): len(ds),
                        T("最低入住日", "Cheapest date"): str(best),
                        T("最低價", "Lowest"): money(rates[best]),
                        T("平均價", "Average"): money(
                            statistics.mean(rates[d] for d in ds)
                        ),
                        T(
                            "最低點數（有房價日）", "Lowest points on priced dates"
                        ): f"{min(pts):,}" if pts else "—",
                    }
                )
        st.markdown(markup + "</div></div>", unsafe_allow_html=True)
        st.dataframe(summary, hide_index=True)
    st.caption(
        T(
            "圓點表示與近期同星期相比異常高或低。手機可左右滑動。報價不完整的月份不宜直接比較平均值。",
            "Dots mark outliers. Swipe horizontally on a phone. Incomplete months may distort averages.",
        )
    )
    st.markdown(T("**前往有報價的月份**", "**Jump to a priced month**"))
    cols = st.columns(4)
    for i, m in enumerate(months):
        cols[i % 4].button(
            f"{m:%Y / %m}",
            on_click=jump,
            args=(m,),
            key="jump" + str(m),
            use_container_width=True,
        )
    st.caption(
        T(
            "選好後回到「房價月曆」查看。",
            "Return to Calendar to view the selected month.",
        )
    )


def events(shown, flags, m, second, money):
    st.subheader(T("房價異常", "Price outliers"))
    st.caption(
        T(
            "以當日前後各 4 週的同星期房價中位數為基準，至少要有 4 筆。高出 50% 或低 30% 時標記。僅反映價格差異，無法推斷實際住房率。",
            "Compares at least four other prices for the same weekday within four weeks either side. Flags rates at least 50% higher or 30% lower. Prices do not measure occupancy.",
        )
    )
    rows = []
    for d in sorted(shown):
        if d in flags:
            base, delta, count = flags[d]
            rows.append(
                {
                    T("入住", "Check-in"): str(d),
                    T("當晚", "Nightly rate"): money(shown[d]),
                    T("同星期中位數", "Weekday median"): money(base),
                    T("差異", "Difference"): f"{delta:+.0%}",
                    T("樣本數", "Samples"): count,
                    T("當日假期", "Holiday"): "、".join(holiday_labels(DAYS.get(d, [])))
                    or "—",
                }
            )
    if rows:
        st.table(rows)
    else:
        st.info(
            T(
                "這兩個月未找到符合門檻的日期，或同星期樣本不足。",
                "No qualifying outliers or insufficient same-weekday data.",
            )
        )
    st.subheader(T("台灣與日本假日", "Holidays in Taiwan and Japan"))
    st.caption(
        T(
            "內建範圍 2026/12/24 至 2027/12/31，含補假，不含學校假期。",
            "Dec 24, 2026 through Dec 31, 2027. Includes observed holidays. School breaks excluded.",
        )
    )
    for d in sorted(DAYS):
        if d.replace(day=1) in (m, second):
            st.write(f"{d}　" + "　".join(holiday_labels(DAYS[d])))
    if date(2027, 2, 1) in (m, second):
        st.caption(
            T(
                "2/12（五）是一般工作日。日本若 2/12 請假，可從 2/11 連休至 2/14。",
                "Feb 12 is a regular Friday. Taking it off connects Japan’s Feb 11 holiday with the weekend.",
            )
        )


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
.days small{display:block;font-weight:550}
.days .points{font-weight:450}
.days a:hover{outline:2px solid #1c74ad}
.bay .days time{display:block;font-size:16px;line-height:24px;font-weight:650;color:inherit}
.bay .days .past{color:#929aab}
.bay .days .missing{color:#54667a}
.bay .days small{white-space:nowrap;font-size:min(13px,2.03cqw);font-variant-numeric:tabular-nums}
.bay .days small i{font-style:normal}
.bay .days .points{font-size:min(12px,2.12cqw);opacity:.95}
@container (max-width: 530px){
.bay .days small i{display:none}
.bay .days small,.bay .days .points{font-size:min(12px,2.85cqw)}
.bay .days b{font-size:12px;padding:3px 0}
.days{gap:2px}
}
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
@media(max-width:700px){.block-container{padding:3.5rem .8rem}.days{gap:2px}.bay section{padding:6px}}
</style>"""
