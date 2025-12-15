import aiohttp
import logging
import json
from .const import API_URL

_LOGGER = logging.getLogger(__name__)

class CWAOpenDataAPI:
    """CWA API Handling."""

    def __init__(self, token):
        self._token = token

    async def get_weather_data(self, data_id, district):
        """Fetch weather data for a specific district."""
        url = f"{API_URL}/{data_id}"
        
        headers = {"accept": "application/json"}
        params = {
            "Authorization": self._token,
            "LocationName": district
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=headers, ssl=False) as response:
                    if response.status != 200:
                        _LOGGER.error(f"Error fetching data: {response.status}")
                        return None
                    return await response.json()
        except Exception as e:
            _LOGGER.error(f"Connection error: {e}")
            return None

    def parse_data(self, raw_data):
        """Parse the raw JSON from CWA."""
        try:
            if not raw_data or "records" not in raw_data:
                _LOGGER.error("Data missing 'records' field")
                return None
                
            records = raw_data["records"]
            location_data = None
            
            # --- 結構相容性處理 ---
            locations_node = records.get("locations") or records.get("Locations")
            
            if locations_node and isinstance(locations_node, list) and len(locations_node) > 0:
                inner_node = locations_node[0]
                location_data = inner_node.get("location") or inner_node.get("Location")
            
            if not location_data:
                location_data = records.get("location") or records.get("Location")

            if not location_data:
                _LOGGER.error(f"Cannot find location data. keys found: {list(records.keys())}")
                return None
                
            location = location_data[0]
            
            weather_element_data = location.get("weatherElement") or location.get("WeatherElement")
            
            if not weather_element_data:
                 _LOGGER.error(f"Cannot find weatherElement. keys found: {list(location.keys())}")
                 return None

            # [DEBUG]
            found_elements = []
            for elem in weather_element_data:
                ename = elem.get("elementName") or elem.get("ElementName")
                if ename:
                    found_elements.append(ename)
            _LOGGER.warning(f"[CWA DEBUG] API returned elements: {found_elements}")

            # 4. 建立元素對照表
            weather_elements = {}
            element_mapping = {
                "T": ["T", "平均溫度", "溫度", "攝氏溫度"],
                "MaxT": ["MaxT", "最高溫度", "最高體感溫度"], # 加入最高溫 (注意: 體感溫度是備選，優先取最高溫度)
                "MinT": ["MinT", "最低溫度", "最低體感溫度"], # 加入最低溫
                "Wx": ["Wx", "天氣現象", "天氣預報綜合描述"],
                "RH": ["RH", "平均相對濕度", "相對濕度", "濕度", "相對溼度"],
                "PoP": ["PoP12h", "12小時降雨機率", "降雨機率", "PoP6h", "6小時降雨機率"]
            }

            for elem in weather_element_data:
                raw_name = elem.get("elementName") or elem.get("ElementName")
                time_data = elem.get("time") or elem.get("Time")
                
                if raw_name:
                    standard_key = raw_name
                    for key, aliases in element_mapping.items():
                        if raw_name in aliases:
                            standard_key = key
                            break
                    
                    # 如果標準 key 已經存在 (例如優先抓到了 '最高溫度')，就不覆蓋
                    # 這樣可以確保優先順序 (例如列表前面的優先)
                    if standard_key not in weather_elements:
                        weather_elements[standard_key] = time_data if time_data else []
            
            # Helper: 安全取得數值 (支援動態 Key)
            def get_val_direct(val_wrapper):
                """從時間區段結構中直接提取數值"""
                val_container = val_wrapper.get("elementValue") or val_wrapper.get("ElementValue")
                if not val_container:
                    return None
                
                val_node = None
                if isinstance(val_container, list) and len(val_container) > 0:
                    val_node = val_container[0]
                elif isinstance(val_container, dict):
                    val_node = val_container
                
                if val_node:
                    val = val_node.get("value") or val_node.get("Value") or val_node.get("dataValue")
                    if val is not None:
                        return val
                    if isinstance(val_node, dict) and len(val_node) > 0:
                        return list(val_node.values())[0]
                return None

            def get_val(elem_name, idx):
                """依索引取得數值 (適用於與 T 時間對齊的資料)"""
                try:
                    vals = weather_elements.get(elem_name, [])
                    if vals and idx < len(vals):
                        return get_val_direct(vals[idx])
                except (KeyError, IndexError, TypeError):
                    pass
                return None
            
            def get_val_by_time(elem_name, target_time):
                """依時間取得數值 (適用於 MaxT, MinT, PoP 等時間區段不同的資料)"""
                slots = weather_elements.get(elem_name, [])
                for slot in slots:
                    p_start = slot.get("startTime") or slot.get("StartTime")
                    p_end = slot.get("endTime") or slot.get("EndTime")
                    if p_start and p_end and p_start <= target_time < p_end:
                        return get_val_direct(slot)
                return None

            current = {}
            daily_forecasts = []
            hourly_forecasts = []
            
            t_times = weather_elements.get("T", [])
            if not t_times:
                _LOGGER.error(f"Cannot find Temperature data (T) after mapping.")
                return None

            for i, slot in enumerate(t_times):
                start_time = slot.get("startTime") or slot.get("StartTime")
                if not start_time:
                    continue

                # 提取基礎數值 (與 T 同步)
                temp_raw = get_val("T", i)
                wx = get_val("Wx", i)
                humidity_raw = get_val("RH", i)
                
                # 提取時間區段數值 (PoP, MaxT, MinT)
                pop_raw = get_val_by_time("PoP", start_time)
                max_t_raw = get_val_by_time("MaxT", start_time)
                min_t_raw = get_val_by_time("MinT", start_time)

                # [DEBUG]
                if i == 0:
                    _LOGGER.warning(f"[CWA DEBUG] Idx 0: T={temp_raw}, MaxT={max_t_raw}, MinT={min_t_raw}, PoP={pop_raw}")

                # 數值轉換
                temp = float(temp_raw) if (temp_raw and str(temp_raw).strip()) else 0
                humidity = int(humidity_raw) if (humidity_raw and str(humidity_raw).strip()) else 0
                
                # 若 PoP 無資料設為 0
                pop = 0
                if pop_raw and str(pop_raw).strip() and str(pop_raw).strip() != " ":
                    try:
                        pop = int(pop_raw)
                    except ValueError:
                        pop = 0
                
                # 若 MaxT/MinT 無資料，暫時使用目前的 T 代替，避免畫圖錯誤
                max_temp = float(max_t_raw) if (max_t_raw and str(max_t_raw).strip()) else temp
                min_temp = float(min_t_raw) if (min_t_raw and str(min_t_raw).strip()) else temp

                data_point = {
                    "datetime": start_time,
                    "temperature": temp,
                    "temperature_high": max_temp, # 新增
                    "temperature_low": min_temp,  # 新增
                    "condition": wx,
                    "humidity": humidity,
                    "precipitation_probability": pop
                }

                if i == 0:
                    current = data_point
                
                hourly_forecasts.append(data_point)
                
                is_new_day = False
                if not daily_forecasts:
                    is_new_day = True
                else:
                    last_date = daily_forecasts[-1]["datetime"][:10]
                    this_date = start_time[:10]
                    if this_date != last_date:
                        is_new_day = True
                
                if is_new_day:
                    daily_forecasts.append(data_point)

            return {
                "current": current,
                "daily": daily_forecasts[:7],
                "hourly": hourly_forecasts[:24]
            }

        except Exception as e:
            _LOGGER.error(f"Failed to parse data: {e}")
            return None