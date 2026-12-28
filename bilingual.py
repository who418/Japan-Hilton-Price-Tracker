"""Per-session language, currency and hotel display names."""

import streamlit as st
import requests
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from threading import Lock
from urllib.parse import urlencode

DEFAULT_FX = (32.20, 32.20 / 0.214)
FX_URL = "https://open.er-api.com/v6/latest/USD"


def parse_fx(payload, now):
    if not isinstance(payload, dict) or payload.get("result") != "success" or payload.get("base_code") != "USD":
        raise ValueError("Invalid USD response")
    rates = payload["rates"]
    if not isinstance(rates,dict) or rates.get("USD") != 1:
        raise ValueError("Invalid base rate")
    ut, uj = rates["TWD"], rates["JPY"]
    if not (1 <= ut <= 1000 and 1 <= uj <= 10000):
        raise ValueError("Invalid rates")
    stamp = datetime.fromtimestamp(payload["time_last_update_unix"], timezone.utc)
    if not -timedelta(minutes=5) <= now - stamp <= timedelta(days=7):
        raise ValueError("Invalid timestamp")
    return stamp, float(ut), float(uj)


class PublicRates:
    """Share only public quotes. Manual values never enter this cache."""
    def __init__(self):
        self.lock = Lock()
        self.last = None
        self.attempt = None
        self.failed = False

    def get(self, now):
        with self.lock:
            current = self.last and self.last[0].date() == now.date()
            if not current and (not self.attempt or now-self.attempt >= timedelta(hours=1)):
                self.attempt = now
                try:
                    response = requests.get(FX_URL, timeout=(8, 10))
                    response.raise_for_status()
                    quote = parse_fx(response.json(), now)
                    if self.last and quote[0] < self.last[0]:
                        raise ValueError("Older snapshot")
                    self.last = quote
                    self.failed = False
                except (requests.RequestException, ValueError, KeyError, TypeError, OverflowError, OSError):
                    self.failed = True
            if self.last and now - self.last[0] <= timedelta(days=7):
                return self.last, self.failed
            return (None, *DEFAULT_FX), True


@st.cache_resource
def fx_store():
    return PublicRates()


def daily_quote():
    return fx_store().get(datetime.now(timezone.utc))


def fx_params():
    s = st.session_state
    if s.fx_auto:
        return {"fx":"auto"}
    return {"fx":"manual", "usdjpy":round(s.uj, 8), "usdtwd":round(s.ut, 8)}


def change_mode():
    s = st.session_state
    if s.fx_auto:
        s.fx_saved = (s.ut, s.uj)
    elif "fx_saved" in s:
        s.ut, s.uj = s.fx_saved
        s.jt = s.ut / s.uj
    for key in ("usdjpy", "usdtwd"):
        if key in st.query_params:
            del st.query_params[key]
    st.query_params.update(fx_params())



def english():
    return st.session_state.get("language") == "en"


def T(zh, en):
    return en if english() else zh


def switch():
    en = not english()
    st.session_state.language = "en" if en else "zh"
    st.session_state.currency = "USD" if en else "JPY"
    st.query_params["lang"] = st.session_state.language
    st.query_params["currency"] = st.session_state.currency


def initialize():
    s = st.session_state
    if "language" not in s:
        s.language = "en" if st.query_params.get("lang", "").lower() == "en" else "zh"
        choice = st.query_params.get("currency", "").upper()
        s.currency = choice if choice in ("USD", "JPY", "TWD") else T("JPY", "USD")
    st.button(
        T("English", "繁體中文"),
        on_click=switch,
        key="switch_language",
        help=T("切換英文並顯示美元", "Switch to Chinese and JPY"),
    )


def currency_change():
    st.query_params["currency"] = st.session_state.currency


def sync_rate(pair):
    s = st.session_state
    if pair == "jt":
        s.uj = s.ut / s.jt
    else:
        s.jt = s.ut / s.uj
    st.query_params.update(fx_params())


def exchange():
    s = st.session_state
    s.setdefault("ut", shared_number("usdtwd", 32.20, 1, 1000))
    s.setdefault("uj", shared_number("usdjpy", 32.20 / 0.214, 1, 10000))
    s.setdefault("jt", s.ut / s.uj)
    side = st.sidebar
    side.radio(
        T("顯示幣別", "Display currency"),
        ["JPY", "TWD", "USD"],
        key="currency",
        horizontal=True,
        on_change=currency_change,
    )
    if "fx_auto" not in s:
        mode = st.query_params.get("fx")
        legacy = "usdtwd" in st.query_params or "usdjpy" in st.query_params
        s.fx_auto = mode=="auto" or (mode!="manual" and not legacy)
    side.checkbox(T("自動取得每日匯率", "Automatic daily exchange rates"), key="fx_auto", on_change=change_mode)
    if s.fx_auto:
        (stamp, s.ut, s.uj), failed = daily_quote()
        s.jt = s.ut / s.uj
        if not stamp:
            side.warning(T("無法取得匯率，暫用固定備用值。可取消自動設定，手動輸入。", "Rates unavailable. Using fixed defaults. Uncheck automatic rates to edit."))
        else:
            if failed:
                side.warning(T("更新失敗，沿用最近一次成功取得的匯率。", "Update failed. Using the last successful quote."))
            elif stamp.date() < datetime.now(timezone.utc).date():
                side.caption(T("目前使用最近一期可取得的資料。","Using the latest published rates available."))
            local=stamp.astimezone(ZoneInfo("Asia/Taipei"))
            side.caption(T(f"來源更新時間（台灣） {local:%Y/%m/%d %H:%M}", f"Source updated {local:%Y/%m/%d %H:%M} Taipei time"))
    side.number_input(
        T("1 美元折合日圓", "JPY per US dollar"),
        min_value=0.000001,
        step=0.1,
        format="%.6f",
        key="uj",
        disabled=s.fx_auto,
        on_change=sync_rate,
        args=("uj",),
    )
    side.number_input(
        T("1 美元折合台幣", "TWD per US dollar"),
        min_value=0.000001,
        step=0.1,
        format="%.5f",
        key="ut",
        disabled=s.fx_auto,
        on_change=sync_rate,
        args=("ut",),
    )
    side.number_input(
        T("1 日圓折合台幣", "TWD per Japanese yen"),
        min_value=0.000000001,
        step=0.001,
        format="%.6f",
        key="jt",
        disabled=s.fx_auto,
        on_change=sync_rate,
        args=("jt",),
    )
    side.caption("[Rates By Exchange Rate API](https://www.exchangerate-api.com)")
    side.caption(T("每日參考匯率，實際刷卡金額依發卡行入帳。取消勾選可手動調整。", "Daily estimates. Card charges may differ. Uncheck to edit.") if s.fx_auto else
        T(
            "手動匯率。修改美元匯率會重算日圓兌台幣；修改日圓兌台幣會反推美元兌日圓。",
            "Manual estimates. Editing either USD rate updates TWD per yen. Editing TWD per yen recalculates JPY per dollar.",
        )
    )
    return (
        s.ut,
        s.ut / s.uj,
        {"JPY": "日圓", "TWD": "新台幣", "USD": "美元"}[s.currency],
    )


REGIONS = dict(
    zip(
        "北海道 東京 千葉 橫濱 小田原 輕井澤 伊豆 名古屋 高山 富山 三重 京都 大阪 神戶 白濱 廣島 福岡 長崎 沖繩".split(),
        "Hokkaido Tokyo Chiba Yokohama Odawara Karuizawa Izu Nagoya Takayama Toyama Mie Kyoto Osaka Kobe Shirahama Hiroshima Fukuoka Nagasaki Okinawa".split(),
    )
)


def region_name(s):
    return T(s, REGIONS.get(s, s))


EVENTS = dict(
    zip(
        "元日 成人之日 建國紀念日 天皇誕生日 春分 春分補假 昭和之日 憲法紀念日 綠之日 兒童節 海之日 山之日 敬老日 秋分 運動日 文化日 勤勞感謝日 元旦 小年夜 除夕 春節 春節補假 和平紀念日 和平紀念日補假 清明節 兒童節補假 勞動節補假 勞動節 端午節 中秋節 教師節 國慶日 國慶補假 光復紀念日 行憲補假 行憲紀念日 元旦補假".split(),
        "New Year's Day|Coming of Age Day|National Foundation Day|Emperor's Birthday|Vernal Equinox|Vernal Equinox (observed)|Showa Day|Constitution Day|Greenery Day|Children's Day|Marine Day|Mountain Day|Respect for the Aged Day|Autumnal Equinox|Sports Day|Culture Day|Labor Thanksgiving Day|New Year's Day|Lunar New Year break|Lunar New Year's Eve|Lunar New Year|Lunar New Year (observed)|Peace Memorial Day|Peace Memorial Day (observed)|Tomb Sweeping Day|Children's Day (observed)|Labor Day (observed)|Labor Day|Dragon Boat Festival|Mid-Autumn Festival|Teachers' Day|National Day|National Day (observed)|Retrocession Day|Constitution Day (observed)|Constitution Day|New Year's Day (observed)".split(
            "|"
        ),
        strict=True,
    )
)


def holiday_labels(items):
    if not english():
        return items
    return [
        ("JP" if x.startswith("日") else "TW") + " · " + EVENTS.get(x[2:], x[2:])
        for x in items
    ]


EN_NAMES = {
    "二世谷希爾頓": "Hilton Niseko Village",
    "二世谷 Hinode Hills": "Hinode Hills Niseko Village",
    "二世谷 The Green Leaf": "The Green Leaf Niseko Village",
    "東京康萊德": "Conrad Tokyo",
    "東京希爾頓（新宿）": "Hilton Tokyo (Shinjuku)",
    "東京台場希爾頓": "Hilton Tokyo Odaiba",
    "東京灣希爾頓（舞濱）": "Hilton Tokyo Bay",
    "成田希爾頓": "Hilton Tokyo Narita Airport",
    "橫濱希爾頓": "Hilton Yokohama",
    "小田原希爾頓溫泉度假村": "Hilton Odawara Resort & Spa",
    "東京有明希爾頓逸林": "DoubleTree by Hilton Tokyo Ariake",
    "橫濱港未來希爾頓花園": "Hilton Garden Inn Yokohama Minatomirai",
    "舊輕井澤 KIKYO": "Kyu Karuizawa KIKYO",
    "名古屋希爾頓": "Hilton Nagoya",
    "富山希爾頓逸林": "DoubleTree by Hilton Toyama",
    "大阪華爾道夫": "Waldorf Astoria Osaka",
    "ROKU KYOTO": "ROKU KYOTO",
    "大阪康萊德": "Conrad Osaka",
    "大阪梅田 Canopy": "Canopy by Hilton Osaka Umeda",
    "大阪希爾頓": "Hilton Osaka",
    "京都希爾頓": "Hilton Kyoto",
    "大阪城希爾頓逸林": "DoubleTree by Hilton Osaka Castle",
    "京都站希爾頓逸林": "DoubleTree by Hilton Kyoto Station",
    "京都東山希爾頓逸林": "DoubleTree by Hilton Kyoto Higashiyama",
    "京都四條烏丸希爾頓花園": "Hilton Garden Inn Kyoto Shijo Karasuma",
    "廣島希爾頓": "Hilton Hiroshima",
    "福岡海鷹希爾頓": "Hilton Fukuoka Sea Hawk",
    "長崎希爾頓": "Hilton Nagasaki",
    "宮古島 Canopy 度假村": "Canopy by Hilton Okinawa Miyako Island Resort",
    "沖繩北谷希爾頓度假村": "Hilton Okinawa Chatan Resort",
    "沖繩瀨底希爾頓度假村": "Hilton Okinawa Sesoko Resort",
    "沖繩宮古島希爾頓度假村": "Hilton Okinawa Miyako Island Resort",
    "那霸希爾頓逸林": "DoubleTree by Hilton Naha",
    "那霸首里城希爾頓逸林（至 2026/12）": "DoubleTree by Hilton Naha Shuri Castle (through Dec 2026)",
    "沖繩北谷希爾頓逸林度假村": "DoubleTree by Hilton Okinawa Chatan Resort",
    "名古屋康萊德": "Conrad Nagoya",
    "Cuvée J2 Hôtel Osaka by Onko Chishin": "Cuvée J2 Hôtel Osaka by Onko Chishin",
    "FAUCHON L’Hotel Kyoto": "FAUCHON L’Hotel Kyoto",
    "Five Spring Resort The Shirahama": "Five Spring Resort The Shirahama",
    "長樂館 Hotel Chourakukan": "Hotel Chourakukan",
    "神戶港灣 La Suite": "Hotel La Suite Kobe Harborland",
    "川奈飯店 Kawana Hotel": "Kawana Hotel",
    "名古屋觀光飯店 ESPACIO（全館參考價）": "Nagoya Kanko Hotel ESPACIO (property-wide rates)",
    "志摩觀光飯店 The Bay Suites": "Shima Kanko Hotel The Bay Suites",
    "SOWAKA": "SOWAKA",
    "高輪花香路": "Takanawa Hanakohro",
    "東京車站飯店": "The Tokyo Station Hotel",
    "The Tower Hotel Nagoya": "The Tower Hotel Nagoya",
    "高山希爾頓度假村": "Hilton Takayama Resort",
    "東京雅敘園": "Gajoen Tokyo",
}


def shared_number(name, default, lo, hi):
    try:
        val = float(st.query_params.get(name, default))
        if lo <= val <= hi:
            return val
    except (ValueError, TypeError):
        pass
    return default


def share():
    from urllib.parse import urlsplit

    base = getattr(st.context, "url", "") or ""
    parts = urlsplit(base)
    if not parts.hostname or parts.hostname in (
        "localhost",
        "127.0.0.1",
        "0.0.0.0",
        "::1",
    ):
        base = ""
    else:
        base = parts._replace(fragment="", query="").geturl()
    with st.sidebar.expander(T("分享英文美元版", "Share in English (USD)")):
        st.caption(
            T(
                "沿用自動或手動匯率模式，預設折抵 US$0。",
                "Keeps automatic or manual rates and sets resort credit to $0.",
            )
        )
        if not base:
            st.caption(
                T(
                    "把以下參數加在公開 App 網址後。",
                    "Append these parameters to the deployed app URL.",
                )
            )
        st.code(
            base + "?lang=en&currency=USD&credit=0&" + urlencode(fx_params()),
            language=None,
        )


def copy_url(code):
    from html import escape
    from urllib.parse import urlencode, urlsplit
    import streamlit.components.v1 as components

    state = st.session_state
    base = urlsplit(getattr(st.context, "url", "") or "")
    root = base._replace(query="", fragment="").geturl() if base.scheme in ("http", "https") else ""
    query = urlencode(dict(lang=state.language, currency=state.currency, hotel=code,
                           credit=0, **fx_params()))
    label = T("Share URL · 複製網址", "Share URL")
    done = T("✓ 已複製網址", "✓ Link copied")
    manual = T("請手動複製", "Copy manually")
    html = f"""<!doctype html><meta charset="utf-8">
    <style>body{{margin:0;display:flex;gap:6px;align-items:center;color-scheme:light dark}}
    button,input{{font:500 14px system-ui;border-radius:8px;padding:0 12px;height:38px;box-sizing:border-box}}
    button{{background:#08665f;color:white;border:none;cursor:pointer;white-space:nowrap}}
    button:hover{{background:#074e49}}input{{min-width:0;width:100%;border:1px solid #888}}</style>
    <button id="copy">{label}</button><input hidden readonly aria-label="URL" id="url" value="{escape(root+'?'+query)}">
    <script>
    const b=document.getElementById('copy'), u=document.getElementById('url');
    let timer;
    b.onclick=async()=>{{
      clearTimeout(timer);
      if(u.value.startsWith('?')){{
        try{{u.value=parent.location.origin+parent.location.pathname+u.value}}catch{{}}
      }}
      let ok=false;
      try{{await navigator.clipboard.writeText(u.value);ok=true}}catch{{
        u.hidden=false;u.focus();u.select();
        try{{ok=document.execCommand('copy')}}catch{{}}
      }}
      u.hidden=ok;b.textContent=ok?'{done}':'{manual}';
      timer=setTimeout(()=>b.textContent='{label}',2500);
    }};
    </script>"""
    if hasattr(st, "iframe"):
        st.iframe(html, height=44)
    else:
        components.html(html, height=44)
