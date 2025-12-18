CWA Opendata Weather for Home Assistant
整合台灣中央氣象署 (CWA) 開放資料平臺的天氣預報，專為 Home Assistant 設計。
提供精確到鄉鎮市區等級的即時天氣、每小時預報以及未來 7 天預報。
This integration retrieves weather data from Taiwan's Central Weather Administration (CWA) OpenData API for specific districts.

✨ 特色 (Features)
 * 鄉鎮等級預報: 支援選擇特定鄉鎮（如：新莊區、竹北市、信義區），資料更精確。
 * 雙重預報模式: 同時支援 每日預報 (Daily) 與 每小時預報 (Hourly) (每 3 小時區間)。
 * 完整氣象數據: 包含溫度、最高/最低溫、降雨機率 (PoP)、濕度與天氣狀況。
 * 極速設定: 內建完整縣市鄉鎮清單，設定時無需等待 API 載入列表。
 * 在地化: 完整繁體中文介面與天氣描述。

🚀 安裝方式 (Installation)
透過 HACS 安裝 (推薦)
 * 開啟 Home Assistant 的 HACS。
 * 點選右上角選單 > Custom repositories。
 * 填入本專案的 GitHub 網址：
   https://github.com/jjjyen/cwa-opendata-weather
 * 類別 (Category) 選擇 Integration。
 * 點擊 Add，接著在列表搜尋 "CWA Opendata Weather" 並安裝。
 * 重新啟動 Home Assistant。
手動安裝
 * 下載本專案的 custom_components/cwa_opendata_weather 資料夾。
 * 將資料夾複製到您的 Home Assistant 設定目錄下的 custom_components/ 內。
 * 重新啟動 Home Assistant。
⚙️ 設定 (Configuration)
 * 前往 設定 > 裝置與服務 > 新增整合。
 * 搜尋 CWA Opendata Weather。
 * 輸入您的 CWA API Token (需先註冊氣象署會員)。
 * 選擇 縣市 (例如：新北市)。
 * 選擇 鄉鎮市區 (例如：新莊區)。
 * 完成！

📊 資料來源與版權
 * 資料來源: 交通部中央氣象署開放資料平臺
 * 使用資料集: 鄉鎮未來1週天氣預報 (F-D0047-093 系列)
 * 更新頻率: 每小時自動更新
Disclaimer: This project is not affiliated with the Central Weather Administration.
