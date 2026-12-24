from bilingual import T, english, region_name, holiday_labels

"""Hilton Japan 2026-12-24. Only public Travelko rates enter the local price log."""

import sqlite3, os, io, csv
from pathlib import Path
from datetime import timedelta, date
from contextlib import closing
import streamlit as st

RESORTS = {"33", "506", "7790", "33297", "44597", "65754", "50242", "59451"}
LIST = "https://www.hilton.com/en/p/hilton-honors/resort-credit-eligible-hotels/"
AMEX = "https://www.americanexpress.com/en-us/account/get-started/hiltonaspire/travel-benefits"
FREE = "https://www.hilton.com/en/hilton-honors/free-night-reward-terms/"


def eligible(h):
    return h["id"] in RESORTS or h["name"] == "Hilton Club The Beach Resort Sesoko"


def net(yen, h, balance, usd, jpy):
    gross = yen * jpy
    return max(0, gross - (balance * usd if eligible(h) else 0))


def total(r, d, n):
    nights = [d + timedelta(days=i) for i in range(n)]
    return sum(r[x] for x in nights) if all(x in r for x in nights) else None


def database():
    path = Path(
        os.environ.get("HILTON_LOG", Path.home() / ".hilton_japan" / "rates.sqlite3")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=8)
    db.execute(
        "CREATE TABLE IF NOT EXISTS prices(hotel TEXT, stay TEXT, observed TEXT, yen INTEGER, PRIMARY KEY(hotel,stay,observed))"
    )
    return db


def record(code, stamp, rates):
    with closing(database()) as db, db:
        db.executemany(
            "INSERT OR IGNORE INTO prices VALUES(?,?,?,?)",
            [
                (code, d.isoformat(), stamp.isoformat(timespec="seconds"), p)
                for d, p in rates.items()
            ],
        )


def history(code, day=None):
    with closing(database()) as db:
        if day:
            return db.execute(
                "SELECT observed,yen FROM prices WHERE hotel=? AND stay=? ORDER BY observed",
                (code, str(day)),
            ).fetchall()
        return db.execute(
            "SELECT stay,observed,yen FROM prices WHERE hotel=? ORDER BY stay,observed",
            (code,),
        ).fetchall()


def save(code, stamp, rates):
    try:
        record(code, stamp, rates)
    except (sqlite3.Error, OSError):
        st.warning(
            T(
                "未能寫入歷史資料，請確認本機資料夾可寫入。",
                "Could not save history. Check folder permissions.",
            )
        )


def download(label, filename, rows):
    buf = io.StringIO()
    csv.writer(buf).writerows(rows)
    st.download_button(label, buf.getvalue().encode("utf-8-sig"), filename, "text/csv")


def log_view(h, initial, money, fx, iso):
    st.subheader(T("同一入住日的房價變化", "Price history by check-in date"))
    st.caption(
        T(
            "依查價時間（台灣）記錄 Travelko 公開房價。重用快取不重複寫入。關閉程式後不會自動抓價。",
            "Public Travelko rates logged in Taipei time. Cached results are recorded once. Tracking stops when the app closes.",
        )
    )
    if not h["id"]:
        st.info(
            T(
                "手動輸入的價格不寫入共用紀錄。",
                "Manual rates are excluded from shared history.",
            )
        )
        return
    try:
        rows = history(h["id"])
        if not rows:
            st.info(T("本館尚無自動查價紀錄。", "No automatic rate history yet."))
            return
        dates = sorted({r[0] for r in rows})
        day = st.selectbox(
            T("追蹤入住日", "Track check-in date"),
            dates,
            index=dates.index(str(initial)) if str(initial) in dates else 0,
            key="history" + h["id"],
        )
        values = [(s[:19].replace("T", " "), p) for d, s, p in rows if d == day]
        first, last = values[0][1], values[-1][1]
        st.write(
            T(
                f"最新 {money(last)}　·　歷史最低 {money(min(p for _, p in values))}　·　相對首次 {last / first - 1:+.1%}",
                f"Latest {money(last)} · Lowest {money(min(p for _, p in values))} · Change since first quote {last / first - 1:+.1%}",
            )
        )
        if len(values) > 1:
            st.line_chart(
                {
                    T("時間", "Time"): [x for x, _ in values],
                    iso: [round(p * fx, 2) for _, p in values],
                },
                x=T("時間", "Time"),
                y=iso,
            )
        else:
            st.caption(
                T(
                    "目前只有一筆，後續重新查價即可比較。",
                    "One observation so far. Refresh later to compare.",
                )
            )
        st.table(
            [
                {T("查價時間", "Retrieved"): s, iso: money(p)}
                for s, p in values[::-1][:10]
            ]
        )
        download(
            T("匯出本館完整歷史", "Export full history"),
            h["id"] + "-history.csv",
            [
                [
                    T("飯店", "Hotel"),
                    T("入住日", "Check-in"),
                    T("台灣查價時間", "Retrieved (Taipei)"),
                    T("日圓", "JPY"),
                ]
            ]
            + [[h["name"], *row] for row in rows],
        )
    except (sqlite3.Error, OSError):
        st.warning(T("無法讀取本機歷史資料。", "Could not read local history."))


def compare_view(
    h, hotels, rates, m, second, n, balance, usd, jpy, load, today, manual, unit
):
    st.subheader(T("同日期比價", "Compare the same dates"))
    st.caption(
        T(
            "加選最多兩館，跨區比較。每一列是獨立行程，折抵僅計一次。缺任何一晚就不比較該館。",
            "Add up to two hotels across regions. Each stay uses the credit once. Missing nights exclude that hotel from the comparison.",
        )
    )
    opts = {x["name"]: x for x in hotels if x != h and x["id"]}
    picks = st.multiselect(
        T("加選飯店（有自動房價的飯店）", "Additional hotels with automatic rates"),
        list(opts),
        max_selections=2,
        key="picks" + h["name"] + str(len(opts)),
    )
    pool = [(h, rates)]
    if picks and st.button(T("更新加選飯店報價", "Refresh additional hotels")):
        for name in picks:
            load.clear(opts[name]["id"], opts[name]["source_name"])
    for name in picks:
        x = opts[name]
        try:
            data, ts = load(x["id"], x["source_name"])
        except Exception:
            st.warning(name + T(" 暫無報價，已略過。", " · No rates found. Skipped."))
            continue
        data = {
            d: p
            for d, p in data.items()
            if d >= today and (x["id"] != "5836" or d.year <= 2026)
        }
        save(x["id"], ts, data)
        pool.append((x, data))
    precision = 2 if unit == "美元" else 0
    factor = {"新台幣": 1, "日圓": 1 / jpy, "美元": 1 / usd}[unit]
    sym = {"新台幣": "NT$", "日圓": "¥", "美元": "US$"}[unit]
    st.caption(
        T(
            f"全部以{unit}（{sym}）顯示，原價是 {n} 晚合計。折抵後金額假設直接向指定飯店刷卡且符合條款。",
            f"{sym} · Total for {n} night(s). Estimates assume eligible direct charges at listed resorts.",
        )
    )
    for i, (x, _) in enumerate(pool, 1):
        st.caption(
            f"{i}　{x['name']}　·　"
            + (T("手動報價", "Manual rate") if i == 1 and manual else "Travelko")
        )
    days = sorted({d for _, r in pool for d in r if d.replace(day=1) in (m, second)})
    rows = []
    for d in days:
        if (d + timedelta(days=n - 1)).replace(day=1) not in (m, second):
            continue
        result = {
            T("入住", "Check-in"): str(d),
            T("退房", "Check-out"): str(d + timedelta(days=n)),
        }
        scores = []
        for i, (x, r) in enumerate(pool, 1):
            t = total(r, d, n)
            key = str(i) if len(pool) > 1 else T("本館", "Main")
            cost = net(t, x, balance, usd, jpy) if t else None
            result[T(f"{key} 原價 {sym}", f"{key} Total {sym}")] = (
                round(t * jpy * factor, precision) if t else None
            )
            result[T(f"{key} 折抵後 {sym}", f"{key} After credit {sym}")] = (
                round(cost * factor, precision) if t else None
            )
            result[T(f"{key} 每晚 {sym}", f"{key} Per night {sym}")] = (
                round(cost * factor / n, precision) if t else None
            )
            result[T(f"{key} 折抵率", f"{key} Savings")] = (
                f"{1 - cost / (t * jpy):.1%}" if t else "—"
            )
            if t:
                scores.append((round(cost * factor, precision), x["name"]))
        if not scores:
            continue
        if len(pool) > 1:
            result[T("最低飯店", "Lowest hotel")] = (
                "、".join(name for v, name in scores if v == min(scores)[0])
                if len(scores) > 1
                else T("資料不足", "Insufficient data")
            )
        rows.append(result)
    if rows:
        import pandas as pd

        df = pd.DataFrame(rows)
        if T("最低飯店", "Lowest hotel") in df:
            df.insert(
                2, T("最低飯店", "Lowest hotel"), df.pop(T("最低飯店", "Lowest hotel"))
            )
        cols = [k for k in df if k.endswith(sym)]
        nets = [k for k in cols if T("折抵後", "After credit") in k]

        def mark(row):
            floor = min((row[k] for k in nets if pd.notna(row[k])), default=None)
            return [
                "background-color:#c6f0db;color:#064d37;font-weight:bold"
                if k in nets and pd.notna(row[k]) and row[k] == floor
                else ""
                for k in row.index
            ]

        # Display formatted amounts and keep numeric amounts for CSV.
        styled = df.style.format(
            {k: ("{:,.2f}" if precision else "{:,.0f}") for k in cols}, na_rep="—"
        ).apply(mark, axis=1)
        st.dataframe(styled, hide_index=True)
        download(
            T("匯出連住比較", "Export comparison"),
            "compare.csv",
            [[f"{i} {x['name']}" for i, (x, _) in enumerate(pool, 1)], list(rows[0])]
            + [list(r.values()) for r in rows],
        )
    else:
        st.info(
            T(
                "連續日期不足，請縮短晚數。",
                "Not enough consecutive nights. Try a shorter stay.",
            )
        )


def reward_labels(text):
    """Parse explicit dates and reward labels only. Reject ambiguous entries."""
    import re
    labels, errors, seen = {}, [], set()
    for i, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line.strip():
            continue
        try:
            d = date.fromisoformat(line[:10].strip())
            if d in seen:
                labels.pop(d, None)
                raise ValueError
            seen.add(d)
            rest = line[10:].strip(" ,，\t|").lower()
            kinds = {k for k in ("standard", "premium") if rest == k or
                     re.search(r"\b" + k + r"\s+room\s+reward\b", rest)}
            if len(kinds) != 1 or re.search(r"\b(no|not|unavailable|sold out)\b", rest):
                raise ValueError
            labels[d] = kinds.pop()
        except ValueError:
            errors.append(i)
    return labels, errors


def fnr_rank(prices, awards, labels, end, yen_per_usd, threshold, credit_yen):
    rows = []
    for d, p in prices.items():
        if end and d + timedelta(days=1) > end:
            continue
        kind = labels.get(d, "unknown" if awards.get(d) else "missing")
        if kind == "premium":
            continue
        rows.append((d, kind, max(0, p-credit_yen), p >= threshold*yen_per_usd - 1e-7))
    return sorted(rows, key=lambda row: (-row[2], -prices[row[0]], row[0]))


def voucher(h, rates, shown, awards, jpy, balance, usd, money):
    st.subheader(T("免費住宿券｜單晚價值排行", "FNR · Sweet Spot Finder"))
    st.markdown(T(f"[Hilton 免費住宿券條款及排除名單]({FREE})",
                  f"[Hilton free night terms and exclusions]({FREE})"))
    if h["brand"] == "Hilton Grand Vacations" or h["id"] == "3849":
        st.info(T("此館屬排除類別或無獨立房價，不列入排行。",
                  "Excluded property or no separate room quote. Ranking disabled."))
        return {}
    st.caption(T(
        "依本館每晚預估淨節省排序。請向 Hilton 核對雙人標準獎勵房、入住人數及券效期。第三方點數無法證明可以用券。",
        "Ranked by estimated net savings at this hotel. Check standard double occupancy, availability and expiry with Hilton. Points alone do not confirm eligibility."))
    left, right = st.columns(2)
    end = left.date_input(T("券到期日（最晚退房日，可留空）", "Expiry · latest checkout (optional)"),
                          value=None, key="expiry")
    threshold = right.number_input(T("高價提醒門檻（單晚原價 US$）", "High-value threshold (nightly USD)"),
                                   min_value=0, value=1000, step=50, key="fnr_usd")
    scope = st.radio(T("搜尋期間", "Search period"), ["all", "view"], key="fnr_scope",
                     format_func={"all":T("所有已載入日期","All loaded dates"),"view":T("月曆兩個月","Displayed months")}.get, horizontal=True)
    prices = rates if scope=="all" else shown
    key = h["original"]
    with st.expander(T("核對 Hilton 房型｜標準房與 Premium", "Check Hilton room types · Standard or Premium")):
        text = st.text_area(T("貼上入住日期和 Hilton 房型，每行一晚。也可直接填 Standard 或 Premium。",
                              "Paste one date and Hilton reward label per line. Standard or Premium also accepted."),
                            placeholder="2027-12-30, Standard Room Reward\n2027-12-31, Premium Room Reward",
                            key="fnr_text_"+key)
        labels, errors = reward_labels(text)
        if errors:
            st.warning(T("格式不明或日期重複，請檢查行號 ", "Check ambiguous or duplicate lines ") + ", ".join(map(str, errors)))
        confirmed = st.multiselect(T("已向 Hilton 確認有標準獎勵房的入住日", "Standard reward dates checked with Hilton"),
                                   sorted(rates), format_func=str, key="fnr_list_"+key)
        for d in confirmed:
            if labels.get(d) == "premium":
                st.warning(T(f"{d} 有衝突，先排除。", f"Conflicting labels on {d}. Excluded."))
            else:
                labels[d] = "standard"
        st.caption(T("Premium 排除。只在目前頁面工作階段使用，換館前請保存原始資料。",
                     "Premium is excluded. Keep your source notes before changing hotels."))
    rows = fnr_rank(prices, awards, labels, end, usd/jpy, threshold,
                    balance*usd/jpy if eligible(h) else 0)
    names = {"standard": T("Standard · 自行核對", "Standard · user checked"),
             "unknown": T("有點數 · 待確認", "Points · unverified"),
             "missing": T("無點數資料", "No points data")}
    stars = {d:k for d,k,_,high in rows if high and k != "missing"}
    n = sum(k=="standard" for k in stars.values())
    st.info(T(f"★ 單晚原價達 US${threshold:,} ｜ 自行核對 Standard {n} 晚 · 有點數待確認 {len(stars)-n} 晚",
              f"★ At least US${threshold:,} · {n} user-checked Standard · {len(stars)-n} with points to verify"))
    st.caption(T("星號是查價提示，不保證可兌換。無點數且未核對的日期不標星。只在開啟此頁時檢查，不會寄送通知。",
                 "Stars flag nights to check, not guaranteed redemptions. Unverified nights without points have no star. In-app alerts only."))
    choices = {"candidate": T("標準房及待確認", "Standard & unverified"),
               "standard": T("只看自行核對 Standard", "User-checked Standard only"),
               "all": T("含無點數資料", "Include missing points")}
    mode = st.radio(T("排行篩選", "Show"), list(choices), format_func=choices.get, horizontal=True, key="fnr_filter")
    high_only = st.checkbox(T("只列達高價門檻的日期", "Only nights meeting the threshold"),key="fnr_high")
    rows = [(d,k,s,high) for d,k,s,high in rows if (high or not high_only) and
            (mode=="all" or k=="standard" or (mode=="candidate" and k=="unknown"))]
    if not rows:
        st.info(T("沒有符合的日期。請檢查到期日、篩選、點數來源或選「含無點數資料」。",
                  "No matches. Check expiry, filters or points, or include missing points."))
        return stars
    result = [{
        T("入住", "Check-in"): str(d),
        T("房型狀態", "Reward status"): ("★ " if d in stars else "") + names[k],
        T("預估淨節省", "Est. net savings"): money(saved),
        T("單晚原價", "Nightly rate"): money(prices[d]),
        T("原價 USD", "Rate USD"): round(prices[d]*jpy/usd, 2),
        T("點數參考", "Points"): f"{awards[d]:,}" if d in awards else "—",
        T("退房", "Check-out"): str(d+timedelta(days=1)),
    } for d,k,saved,_ in rows]
    st.dataframe(result, hide_index=True)
    st.caption(T("淨節省＝原價減去假設付現可用的 Resort Credit，每晚獨立試算，不可加總。若額度留給其他住宿，請比較原價。排行篩選不改變月曆星號。",
                 "Net savings subtract the assumed resort credit for a cash stay. Each night is independent. Use gross rates if reserving credit for another stay. Table filters do not change calendar stars."))
    return stars
