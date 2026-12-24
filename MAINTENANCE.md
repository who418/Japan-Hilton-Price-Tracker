請協助我進行 Hilton Japan Price Tracker 的定期維護（Routine Maintenance）。

一、專案背景

這是先前由您協助我開發的日本 Hilton 飯店房價查詢 App。

目前穩定版本：V17
初始完成日期：2026-12-24
開發語言：Python
使用框架：Streamlit
部署環境：GitHub + Streamlit Community Cloud
使用介面：繁體中文及英文
使用設備：MacBook Air、iMac、iPhone

請以我提供的最新完整程式 ZIP 或 GitHub Repository 為基礎進行維護。如果無法取得最新程式碼，請先向我索取，不要自行重新開發。

二、本次維護項目

請主動上網查詢最新官方資料，完成以下工作。

1. 台灣及日本國定假日更新
- 更新當年度及未來兩年的國定假日。
- 包含補假、連續假期及特殊放假日。
- 日本以內閣府官方資料為準。
- 台灣以行政院人事行政總處官方資料為準。
- 尚未正式公告的日期請勿自行推測。
- 同步更新中英文假日名稱。

2. 日本 Hilton 飯店名單更新
- 比對 Hilton 官方網站最新日本飯店名單。
- 包含 Hilton、Conrad、Waldorf Astoria、DoubleTree、
  LXR、Curio Collection、Canopy、Hilton Garden Inn、
  Tapestry Collection、SLH 及其他 Hilton Honors 合作品牌。
- 新增新開幕及已開放預訂的飯店。
- 移除或修正已歇業、更換品牌及退出合作的飯店。
- 核對飯店所在地區、品牌、中英文名稱。
- 核對 Travelko Hotel ID。
- 核對 StayWithPoints 對應網址。
- 核對 Hilton 官方飯店代碼及 Standard Room 月曆連結。
- 無法確認的資料請明確標示，不可自行捏造。

3. Amex Hilton Aspire Resort Credit 更新
- 查詢 Hilton 及 American Express 官方最新條款。
- 核對日本所有符合 Resort Credit 的指定飯店。
- 更新新增及取消資格的飯店。
- 核對折抵金額、適用期間、付款及預訂限制。
- 更新官方資料最後核對日期。
- 如果信用卡權益有重大變更，請特別提醒我。

4. Web Scraping 健康檢查
- 確認 Travelko 每晚房價能否正常取得。
- 確認 StayWithPoints 點數能否正常取得。
- 檢查網站 HTML 結構及資料格式是否變更。
- 檢查飯店名稱、日期、房價及點數是否正確對應。
- 確認跨年度及未來月份查詢正常。
- 不可將資料讀取失敗誤判為 Sold Out。
- 不可使用模擬資料取代正式查詢結果。

5. 程式及套件維護
- 檢查 Python、Streamlit、Pandas 及其他套件的相容性。
- 修正已棄用的函式及相關警告。
- 檢查 requirements.txt 是否需要更新。
- 確認 Streamlit Community Cloud 可以正常部署。
- 檢查公開分享及使用者資料安全性。

6. Regression Test（回歸測試）
請確認以下既有功能均能正常運作：

- Home 首頁重設功能
- Share URL 一鍵複製
- 中英文介面切換
- 地區、品牌及飯店下拉選單
- JPY、TWD、USD 幣別及匯率連動
- 每晚現金房價
- Hilton Honors Points
- 雙月份房價月曆
- 全年房價熱力圖
- 國定假日與異常房價分析
- 三館同時比較
- Aspire Resort Credit 折抵試算
- 連續住宿費用計算
- 點數兌換價值分析
- 歷史房價追蹤
- Hilton 日本飯店超連結
- Hilton 航空同業優惠超連結
- 本館 Standard Room 月曆查詢超連結
- 桌機及手機版面顯示

三、維護原則

1. 本次以資料更新、錯誤修正及相容性維護為主。
2. 保留目前穩定版本的 UI、UX、版面及操作流程。
3. 未經我同意，不要大幅重新設計介面或增加不必要的功能。
4. 不要重新加入已移除的 Tripadvisor、OCR 截圖辨識、
   Standard Room 手動核對及 FNR 高價提醒功能。
5. 不使用付費 API，不增加任何訂閱成本。
6. 優先採用免費、合法、穩定的資料來源。
7. 保留現有歷史房價資料及資料庫相容性。
8. 如果發現值得改善的新功能，請另外列出建議，
   不要直接加入正式版本。
9. 請區分實際網路測試、模擬測試及尚未驗證的項目。
10. 不要直接修改我的 GitHub Repository 或正式環境，
    除非我另外授權。

四、完成後請提供以下成果

1. Maintenance Report（維護報告）
- 維護日期
- 原始版本及更新後版本
- 更新前後差異比較表
- 新增、移除及異動的飯店清單
- Resort Credit 資格異動
- 國定假日更新範圍
- 已修正的問題
- 測試結果
- 已知限制及未解決問題
- 官方資料來源連結

2. GitHub 更新專用 ZIP
- 只包含本次需要新增或覆蓋的檔案。
- 解壓縮後可以直接上傳至 GitHub。
- 明確列出需要覆蓋、新增及刪除的檔案。
- 如果不需要修改的檔案，請勿放入更新包。

3. 完整程式備份 ZIP
- 包含全部正常執行所需的程式及設定檔案。
- 包含更新後的 README.md。
- 包含測試程式。
- 包含 Mac 本機啟動方式。
- 不包含私人金鑰、暫存檔及虛擬環境。

4. GitHub 更新 SOP
- 說明這次需要上傳哪些檔案。
- 提供英文 Commit Message。
- 提供建議的 GitHub Release Tag。
- 提供必要時的 Rollback 步驟。
- 建議下一次例行維護時間。

五、版本及檔案命名規則

請延續目前的版本編號，不要重新從 V1 開始。

例行維護使用次版本編號，例如：
V17.1、V17.2、V17.3

重大功能更新才使用：
V18、V19、V20

所有 ZIP 檔案名稱前面必須加入實際產出日期，
以台灣時間為準，格式為 YYYY-MM-DD。

例如：

2027-06-15_Hilton-Japan-v17.1-GitHub.zip
2027-06-15_Hilton-Japan-v17.1.zip

請完成實際程式修改、測試及 ZIP 打包，
不要只提供修改建議或程式碼片段。

如果維護過程中有需要我決定的重大事項，
可以隨時向我確認。
