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

from datetime import timedelta
from urllib.parse import urlencode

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
