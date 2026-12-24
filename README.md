# 日本 Hilton 房價月曆 V15
 
Use the English button for USD prices. To share with colleagues, open Share in English (USD) in the sidebar and copy the link. The shared view starts with zero resort credit. Exchange rates are manual. Enter the yen equivalent of US$1, e.g. 150 for ¥150 per dollar.

上方按鈕切換繁中與英文。側欄「分享英文美元版」提供零折抵連結。若只顯示問號開頭的參數，請接在已部署的網址後。匯率為手動設定，預設以 32.20 ÷ 0.214 推算每美元約 150.47 日圓。調整美元兌日圓會同步更新日圓兌台幣。

## 由 V12 或 V14 更新至 GitHub
解壓縮 GitHub 更新包後，進入既有 Repository 的 app.py 所在目錄，在 Add file → Upload files 一起上傳 app.py、standard.py、calendar_ocr.py、requirements.txt、packages.txt 並 Commit changes。不要刪除原本的 rates.py 和 hotels.csv。首次部署請用完整包，十個檔案同層，入口 app.py。建議 Python 3.12。已改動的測試檔和說明書不影響正式部署。

## 看懂新版
- 熱力圖依當前飯店全部可見未來報價的百分位著色，同價取排名中點。灰格表示缺報價或已過去。不同飯店的相同顏色不代表價格相同。
- 房價月曆的藍線顯示每晚預算內日期。日期只顯示數字。窄螢幕依月曆上方的幣別及點數說明判讀。「假日與異常」顯示細節。台日假日內建 2026/12/24 至 2027/12/31。以日本內閣府與台灣行政院人事行政總處行事曆為參考，非學校行事曆。
- 異常價與前後各四週相同星期的中位數比較，不包含當天。至少四筆資料，漲幅達 50% 或跌幅達 30% 時標示。只表示價格差異。
- 幣別可在側欄調整。手動原始報價、預算與歷史資料請依各欄位幣別輸入。

2026-12-24 版。解壓後在 Hilton-Japan-v15 目錄開啟 Terminal，執行 `bash start.command`。首次建立獨立 Python 環境。部署至 Streamlit 時請一起上傳 app.py、rates.py、benefits.py、insights.py、bilingual.py、standard.py、calendar_ocr.py、packages.txt、hotels.csv、requirements.txt，入口為 app.py。請勿上傳 .venv 或本機資料庫。

## 使用新功能
1. 左側「只顯示 Aspire Resort Credit 指定飯店」保留全部地區，數字為指定館數／總館數。若選擇大阪等無指定館的地區，可按畫面按鈕取消篩選，保留目前地區。名單依 2026/12/24 官方頁面核對，9 館含一間手動報價的瀨底 Hilton Club。日期之後如有異動，請核對官方名單並更新 benefits.py 的 RESORTS 及 eligible。
2. 填入交易所屬半年的可用美元額度與手動匯率。設定住宿晚數並在月曆下選入住日。每一組住宿獨立試算，台幣實付估計＝日圓總額 × 台幣／日圓 − 可用美元 × 台幣／美元，最低零。未列名的飯店折抵為零。這不是信用卡帳戶查詢，亦不追蹤已消費額度。跨半年不會自動多扣一次。直接向合資格飯店交易才可能適用，Travelko 報價只是比價基準，請用手動模式輸入可取消、非預付、飯店直接收款的報價再試算。
3. 「三館比價」可加選兩館，顯示雙月內完整連住的每個起日，按編號對照館名。主館可手動輸入，其他選項限可自動查價的飯店。點欄名可排序。各館是替代方案，請勿把不同列的折抵重複相加。
4. 「免費住宿券」只列已手動核對 Standard 且有房價的日期。以最晚退房日判斷效期，Premium、未核對和需重查一律不列入。
5. 「房價歷史」選同一入住日，查看觀察紀錄、趨勢與歷史最低價。主館與加選館成功查詢的所有未來公開房價會寫到 ~/.hilton_japan/rates.sqlite3。只有執行查詢時記錄，無背景排程，不回填過往日期。相同快取時間不重複記錄。手動輸入、可用額度、會員資料與點數不寫入歷史資料庫。雲端執行時，同一執行個體的使用者共用公開價格紀錄，重啟或重新部署可能遺失資料，長期保存建議本機使用並備份資料庫。可設定環境變數 HILTON_LOG 自訂資料庫檔案路徑。
6. 本機回歸測試用 `.venv/bin/python test_app.py`，使用獨立測試資料庫與模擬房價。

[指定飯店](https://www.hilton.com/en/p/hilton-honors/resort-credit-eligible-hotels/) · [美國 Amex 條款](https://www.americanexpress.com/en-us/account/get-started/hiltonaspire/travel-benefits) · [免費住宿券條款](https://www.hilton.com/en/hilton-honors/free-night-reward-terms/)

## Mac 啟動
先解壓縮，以 Python 3.11 或 3.12 執行。開啟 Terminal，輸入 cd 加一個空格，拖入包含 app.py 的資料夾並按 Return。輸入以下指令，首次會建立獨立環境並安裝套件。

```bash
bash start.command
```

下次也可在同一目錄執行該指令。瀏覽器未自動開啟時，點 Terminal 的 Local URL。按 Control + C 停止。舊版可以保留在另一個資料夾。

## 操作
1. 選地區、品牌或聯盟，再選飯店。All 表示不限條件，畫面一次顯示一家。品牌只列當區有的選項。東京灣希爾頓可以從東京和千葉找到。
2. 選起始月份。日曆顯示兩個月，窄螢幕會上下排列。側欄可切換幣別、匯率、每晚預算與連住晚數。台幣匯率為手動估算。
3. 點日期可前往來源。連住試算只採用兩個月內完整連續的報價，可能來自不同平台及房型。下載 CSV 可保留當前雙月的日圓紀錄。
4. 手動模式可貼上每行一筆的未來日期及價格，例如 2027-05-17,23000 。切換飯店或關閉視窗前請先匯出。

## 來源與限制
2026/12/24 整理的靜態名單有 19 個地區、11 個品牌或合作分類、53 館。每次只查目前選取的一館，快取一小時。飯店名單不會隨開幕自動新增。維護時請更新 hotels.csv，id 是 Travelko 日本住宿編號，source_name 必須符合來源的日文標題。若來源改名或版面更動，程式會停止顯示未確認的資料。
- https://hiltonjapan.co.jp/
- https://www.hilton.com/en/brands/small-luxury-hotels-slh/participating-hotels/
- https://www.hilton.com/en/locations/japan/hilton-grand-vacations/
- https://www.tour.ne.jp/j_hotel/ （各館日別最安値）

50 館有自動查價來源，含 12 間 SLH 合作飯店，其中名古屋觀光飯店為全館底價，不代表 ESPACIO。那霸首里城限 2026 年底以前。三間 Hilton Grand Vacations 提供官方網站及手動模式。資料為兩位成人每晚含稅參考價格，非 Google 或 Hilton 官網即時報價。請另行確認入住人數、兒童、會員權益、稅費及取消條件。破折號代表無報價，不一定售罄。若連線受限，可貼上自行查得的房價。請勿頻繁更新。

## Streamlit Community Cloud
將 app.py、hotels.csv、rates.py、benefits.py、insights.py、bilingual.py、standard.py、calendar_ocr.py、packages.txt 及 requirements.txt 放到同一個 GitHub 專案根目錄，入口選 app.py。勿上傳 .venv。雲端來源可用性需另測。可在本機執行 .venv/bin/python test_app.py 測試介面，測試使用模擬資料，正式程式不會使用模擬報價。

## 現金與 Hilton Honors 點數比較
- 側欄開啟比較後會嘗試載入所選飯店的 StayWithPoints 公開月曆，快取 1 小時。hotels.csv 的 points_slug 是 https://staywithpoints.com/hotel/japan/ 後面的識別名稱。32 館有對應頁面，不保證有逐日資料。只接受能核對可用日期及數字的報價。沒有報價不代表滿房。若想只看現金可關閉比較。
- 「補入或修正點數」可貼多行，例如 2027-01-17,51000。輸入的是單晚完整點數，不是千點單位。手動輸入優先，離開前請匯出。選擇未支援自動現金的飯店要先輸入現金。CSV 和價值排行以有現金價的日期為準。
- 每萬點價值越高，代表相同點數換到的參考金額越高。兩個來源可能房型不同，也可能是高級客房兌換。建議在 Hilton 核對相同房型、取消條件、稅費與入住人數，並用手動模式重算。連住為逐晚單純加總，不會預設符合第五晚免費。每萬點價值以折抵前價格計算。

## Standard 查房 · V14
以 V12 為基礎，無需 API、訂閱或 Secrets。未接入 Hilton 即時庫存。程式不讀取 Hilton 網頁或帳戶，不用現金或點數推定資格。

1. 選飯店後，按「Standard 查房」。選入住日和選填的最晚退房日。點日期或官網連結，在 Hilton 核對飯店、日期、一晚、兩位成人與 Use Points。若連結失效或未帶入參數，改用本館官網備用入口，手動選日期和 Use Points，並在房型頁找 Standard Room Reward。現金標準房和 Premium 不算。
2. 用「本館整月」選日期批次標記，或用「同日跨館」開啟表中各筆連結，核對後選擇多館一起記錄。不要把載入失敗記成沒房。三間 Hilton Grand Vacations 不列入 FNR 比較。年度、飯店更名及資格請以官網為準。
3. 「同日跨館」另按「查已核對館別的現金價」才抓取 Travelko 報價，逐館更新可能需時，缺價或來源不明時留白。原價與淨節省估算僅供同晚比較。
4. 記錄時間為按下按鈕的時間，台灣時區。滿 24 小時後下次操作時改列需重查。核對結果不是保留房間。共享網址不傳送你的記錄。重整或關閉前下載 JSON，之後可匯入，合併同館同日較新的記錄。

Choose Standard check, then verify the one-night Standard Room Reward on Hilton. If the link resets, use the hotel website and select Use Points manually. Mark several dates or hotels together. Only user-checked Standard entries under 24 hours old qualify for comparison. Use Save notes to download or restore your personal records before leaving. No paid APIs, subscription, automatic inventory monitoring or account credentials.

## V15 截圖辨識 / Screenshot OCR

Cloud 更新包 5 個檔案要放在 app.py 同一層。packages.txt 安裝 Tesseract 英文辨識，requirements.txt 安裝 Python 套件。若已自訂這兩個檔案，請合併相依項目。Mac 若已安裝 Homebrew，先執行 brew install tesseract，再執行 bash start.command。若沒有 Tesseract 仍可使用手動核對。

1. 選館 → Standard 查房 → 截圖辨識。使用英文版單晚點數月曆，每張圖只含一個月份，保留格線、完整日期及房型。支援 PNG、JPEG、WebP，最大 12 MB 或 1800 萬像素。請先裁掉個人資訊。圖片會傳給執行 Streamlit 的主機，不會傳給第三方 OCR 服務。
2. 手動確認截圖年月、飯店及截圖當時的台灣日期時間，預設時間為上傳時間。若年月不在選項內，調整最上方入住日。日期範圍只採計一晚入住，跨年 31-1 記為 31 日。截斷、重複或缺少格線的欄位可能漏讀，請對照原圖。
3. 在「結果」修改或略過，勾選核對後按確認匯入。只認英文房型文字，不根據顏色或點數推斷。原始點數僅供核對，不會覆蓋價格來源。未辨識與日期漏讀不會清除既有紀錄。若有錯誤可回本館整月清除或更正。
4. 只有未滿 24 小時的 Standard 才列入排序，並非即時庫存。下載核對紀錄可保存狀態和時間，不含截圖。過去日期、晚於券效期退房及已存在更新核對紀錄者不覆蓋。

Select your hotel → Standard check → Screenshot OCR. Use an English single-month Hilton calendar showing one-night stays and clear date ranges. Review the hotel, year, month, Taipei capture time and results before importing. Image processing runs on the app host. No third-party OCR API or subscription. On Mac install Tesseract with brew install tesseract. On Streamlit Cloud include packages.txt and requirements.txt.
