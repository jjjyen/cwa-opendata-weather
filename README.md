# CWA Opendata Weather

整合台灣中央氣象署 (CWA) 開放資料平臺的天氣預報，專為 Home Assistant 設計。

## Installation

**HACS custom repository:** `jjjyen/cwa-opendata-weather`

Or manually copy `cwa_opendata_weather` folder from [latest release](https://github.com/jjjyen/cwa-opendata-weather/releases) to `/config/custom_components` folder.

## Configuration

Add integration via Home Assistant UI.

1. Go to **Settings** > **Devices & Services**.
2. Click **+ ADD INTEGRATION**.
3. Search for **CWA Opendata Weather**.
4. Enter your CWA API Token.
5. Select your District.

## Usage

This integration creates a weather entity (e.g., `weather.xin_yi_qu`) with:

- Condition (Sunny, Rainy, etc.)
- Temperature
- Humidity
- Forecast (Daily/Hourly)

## About

Data provided by [Central Weather Administration](https://www.cwa.gov.tw/).

[github.com/jjjyen/cwa-opendata-weather](https://github.com/jjjyen/cwa-opendata-weather)