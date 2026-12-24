"""Local OCR of English Hilton one-night calendar screenshots."""

import re, os, io, csv, subprocess, shutil
from datetime import date, datetime, timedelta
from statistics import median
import numpy as np
from PIL import Image, ImageOps


def engine():
    return shutil.which("tesseract") or next(
        (
            p
            for p in ("/opt/homebrew/bin/tesseract", "/usr/local/bin/tesseract")
            if os.access(p, os.X_OK)
        ),
        None,
    )


def lines(a, axis):
    # Find straight, darker cell boundaries, even on a light green cell.
    z = a.astype(np.int16)
    z = z if axis == 0 else z.T
    gap = max(3, round(min(a.shape) * 0.004))
    darker = z[:, gap:-gap] + 6 < np.minimum(z[:, : -gap * 2], z[:, gap * 2 :])
    indices = np.flatnonzero(darker.mean(axis=0) > 0.44) + gap
    if not len(indices):
        return []
    return [
        round(float(x.mean()))
        for x in np.split(indices, np.where(np.diff(indices) > 3)[0] + 1)
    ]


def bounds(a, axis):
    size = a.shape[1 - axis]
    edges = lines(a, axis)
    if not edges:
        return []
    gaps = [b - a for a, b in zip(edges, edges[1:]) if b - a >= 65]
    if not gaps:
        gaps = [v for v in (edges[0], size - edges[-1]) if v >= 70]
    if not gaps:
        return []
    pitch = median(gaps)
    if edges[0] > 0.85 * pitch:
        edges.insert(0, max(0, round(edges[0] - pitch)))
    if size - edges[-1] > 0.39 * pitch:
        edges.append(min(size, round(edges[-1] + pitch)))
    return [
        (x, min(y, round(x + pitch)), round(pitch))
        for x, y in zip(edges, edges[1:])
        if 0.38 * pitch <= y - x <= 1.3 * pitch
    ]


def recognize(tiles, header):
    # Batch cells vertically, keeping OCR boxes attached to their source cell.
    stride = 108 if header else 272
    width = 480
    stack = Image.new("L", (width, len(tiles) * stride), 255)
    for idx, t in enumerate(tiles):
        t = t.resize(
            (round(t.width * (stride - 30) / t.height), stride - 30),
            Image.Resampling.LANCZOS,
        )
        if header:
            t = t.point(lambda p: 0 if p < 200 else 255)
        stack.paste(t, (max(0, (width - t.width) // 2), idx * stride + 15))
    buf = io.BytesIO()
    stack.save(buf, format="PNG")
    cmd = [engine(), "stdin", "stdout", "-l", "eng", "--psm", "6" if header else "11"]
    if header:
        cmd += ["-c", "tessedit_char_whitelist=0123456789-"]
    proc = subprocess.run(
        cmd + ["tsv"],
        input=buf.getvalue(),
        capture_output=True,
        timeout=35,
        check=True,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    )
    results = [[] for _ in tiles]
    for row in csv.DictReader(
        io.StringIO(proc.stdout.decode("utf8")), delimiter="\t", quoting=csv.QUOTE_NONE
    ):
        if row["level"] == "5" and row["text"]:
            idx = (int(row["top"]) + int(row["height"]) // 2) // stride
            if idx < len(results):
                results[idx].append(row["text"])
    return [" ".join(words) for words in results]


def scan(data):
    if not engine():
        raise FileNotFoundError
    if len(data) > 12 * 1024**2:
        raise ValueError
    with Image.open(io.BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as src:
        if src.width * src.height > 18000000:
            raise ValueError
        im = ImageOps.exif_transpose(src).convert("L")
    im.thumbnail((3600, 4200))
    a = np.asarray(im)
    xs, ys = bounds(a, 0), bounds(a, 1)
    if not xs or not ys or len(xs) > 9 or len(ys) > 9:
        return []
    heads, bodies = [], []
    for top, bottom, h in ys:
        for left, right, w in xs:
            if np.min(a[top + 4 : bottom - 4, left + 4 : right - 4]) > 180:
                continue
            heads.append(
                im.crop(
                    (
                        left + round(0.022 * w),
                        top + round(0.025 * h),
                        min(right - 3, left + round(0.43 * w)),
                        top + round(0.18 * h),
                    )
                )
            )
            bodies.append(
                im.crop((left + 3, top + round(0.29 * h), right - 3, bottom - 3))
            )
    result = []
    for i in range(0, len(heads), 16):
        dates = recognize(heads[i : i + 16], True)
        texts = recognize(bodies[i : i + 16], False)
        result.extend(zip(dates, texts))
    return result


def classify(items, year, month):
    records = {}
    duplicates = set()
    for header, text in items:
        m = re.fullmatch(r"(\d{1,2})(?:-(\d{1,2}))?", header.replace(" ", ""))
        if not m:
            continue
        try:
            d = date(year, month, int(m[1]))
        except ValueError:
            continue
        if m[2] and (d + timedelta(days=1)).day != int(m[2]):
            continue
        flat = re.sub("[^a-z]", "", text.lower())
        hits = [
            k
            for k, key in [
                ("standard", "standardroomreward"),
                ("premium", "premiumroomreward"),
                ("sold", "soldout"),
            ]
            if key in flat
        ]
        kind = hits[0] if len(hits) == 1 else "unknown"
        if kind != "sold" and not m[2]:
            kind = "unknown"
        points = re.search(r"\b\d{1,3}(?:,\d{3})+\b", text)
        if d in records:
            duplicates.add(d)
        records[d] = (kind, points[0] if points else "—")
    return {k: v for k, v in sorted(records.items()) if k not in duplicates}


def review(h, day, end, today):
    import hashlib
    import streamlit as st
    from bilingual import T
    from standard import name, code, valid, TZ, labels

    st.markdown(
        T(
            "**匯入英文版 Hilton 單晚點數月曆**",
            "**Import an English Hilton one-night points calendar**",
        )
    )
    st.caption(
        T(
            "每次上傳一個月，保留格線、日期和完整英文房型。請裁掉姓名、會員編號等個資。圖片由執行 App 的主機辨識，不送外部 OCR 服務。",
            "Upload one month with grid lines, dates and full English reward labels. Crop out personal information. OCR runs on the app host without a third-party OCR service.",
        )
    )
    if not engine():
        st.warning(
            T(
                "此主機缺少 Tesseract。Cloud 請上傳 packages.txt，Mac 請執行 brew install tesseract。仍可手動核對。",
                "Missing Tesseract. Deploy packages.txt on Cloud or run brew install tesseract on Mac. Manual checks remain available.",
            )
        )
        return
    s = st.session_state
    if "ocr_flash" in s:
        st.success(s.pop("ocr_flash"))
    key = code(h)
    file = st.file_uploader(
        T("選擇截圖（最多 12 MB）", "Screenshot (up to 12 MB)"),
        type=["png", "jpg", "jpeg", "webp"],
        key="screen_" + key + str(s.get("scan_id", 0)),
    )
    if not file:
        s.pop("ocr_preview", None)
        return
    data = file.getvalue()
    token = hashlib.sha256(data).hexdigest()[:22] + key
    if s.get("ocr_preview", {}).get("token") != token:
        s.pop("ocr_preview", None)
        try:
            with st.spinner(T("辨識格線與房型…", "Reading dates and room labels…")):
                items = scan(data)
        except (
            OSError,
            ValueError,
            subprocess.SubprocessError,
            Image.DecompressionBombError,
            OverflowError,
            RuntimeError,
        ):
            st.error(
                T(
                    "無法辨識。請檢查英文 Tesseract、影像尺寸及格式。",
                    "OCR failed. Check English Tesseract, image size and format.",
                )
            )
            return
        s.ocr_preview = dict(
            token=token,
            items=items,
            now=datetime.now(TZ).replace(second=0, microsecond=0),
        )
    snap = s.ocr_preview
    st.image(data)
    a, b, c = st.columns(3)
    base = day.replace(day=1)
    months = [date(base.year + i // 12, i % 12 + 1, 1) for i in range(36)]
    month = a.selectbox(
        T("截圖年月（請核對）", "Calendar month (verify)"),
        months,
        index=base.month - 1,
        format_func=lambda x: x.strftime("%Y-%m"),
        key="month_" + token,
    )
    captured = b.date_input(
        T("截圖日期（台灣）", "Captured · Taipei"),
        value=snap["now"].date(),
        max_value=datetime.now(TZ).date(),
        key="taken_" + token,
    )
    value = c.text_input(
        T("截圖時間（台灣 HH:MM）", "Time · Taipei HH:MM"),
        value=snap["now"].strftime("%H:%M"),
        key="time_" + token,
        max_chars=5,
    )
    try:
        clock = datetime.strptime(value.strip(), "%H:%M").time()
    except ValueError:
        st.warning(
            T(
                "請輸入 24 小時制時間，例如 16:08。",
                "Enter a 24-hour time such as 16:08.",
            )
        )
        return
    stamp = datetime.combine(captured, clock, tzinfo=TZ)
    now = datetime.now(TZ)
    if stamp > now:
        st.warning(T("截圖時間不可晚於現在。", "Capture time cannot be in the future."))
        return
    if now - stamp >= timedelta(days=1):
        st.warning(
            T(
                "超過 24 小時的紀錄只會顯示需重查。",
                "Checks older than 24 hours will be stale.",
            )
        )
    results = classify(snap["items"], month.year, month.month)
    if not results or not any(k != "unknown" for k, p in results.values()):
        st.warning(
            T(
                "沒有可辨識的房型。請保留至少兩欄、完整格線和清晰的英文房型，或改用手動標記。",
                "No room labels recognized. Keep at least two columns, clear lines and English labels, or check manually.",
            )
        )
        return
    st.write(f"**{name(h)} · {month:%Y-%m}**")
    st.caption(
        T(
            "核對並修改「結果」，略過不確定的日期。點數只供校對，不會修改原報價。較新的紀錄、過去日期和不適用日期不會被覆蓋。",
            "Edit Result or skip uncertain dates. Points are for review only. Newer notes, past dates and excluded stays are protected.",
        )
    )
    options = {
        "unknown": T("略過", "Skip"),
        "standard": "Standard",
        "premium": "Premium",
        "sold": "Sold out",
    }
    back = {v: k for k, v in options.items()}
    book = s.standard_notes
    rows = []
    for d, (kind, p) in results.items():
        old = book.get((key, d))
        rows.append(
            dict(
                date=str(d),
                points=p,
                previous=labels()[old[0]] if old else "—",
                result=options[kind],
            )
        )
    ident = token + str(month)
    table = st.data_editor(
        rows,
        key="ocr_edit_" + ident,
        hide_index=True,
        disabled=["date", "points", "previous"],
        column_config={
            "date": T("入住日", "Check-in"),
            "points": T("辨識點數", "OCR points"),
            "previous": T("原紀錄", "Previous"),
            "result": st.column_config.SelectboxColumn(
                T("結果", "Result"), options=list(back), required=True
            ),
        },
    )
    changes = {}
    for row, d in zip(table, results):
        old = book.get((key, d))
        kind = back.get(row["result"], "unknown")
        if (
            kind != "unknown"
            and d >= today
            and valid(h, d, end)
            and (not old or old[1] <= stamp)
        ):
            changes[key, d] = (kind, stamp)
    total = len(changes)
    yes = sum(k == "standard" for k, t in changes.values())
    st.write(
        T(
            f"將寫入 {total} 晚，其中 Standard {yes} 晚。略過 {len(rows)-total} 晚。",
            f"Saving {total} nights including {yes} Standard. Skipping {len(rows)-total}.",
        )
    )
    check = st.checkbox(
        T(
            f"已核對 {name(h)}、{month:%Y-%m}、截圖時間及每晚結果",
            f"I checked {name(h)}, {month:%Y-%m}, capture time and results",
        ),
        key="ok_" + ident,
    )
    if st.button(
        T("確認匯入", "Import checks"),
        disabled=not check or not changes,
        type="primary",
        key="save_" + ident,
    ):
        book.update(changes)
        s.ocr_flash = T(
            f"已匯入 {total} 晚，Standard 共 {yes} 晚。",
            f"Imported {total} nights including {yes} Standard.",
        )
        s.scan_id = s.get("scan_id", 0) + 1
        s.pop("ocr_preview", None)
        st.rerun()
