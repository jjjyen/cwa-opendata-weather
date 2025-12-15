from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.const import Platform, CONF_API_TOKEN
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
import logging
from datetime import timedelta

from .const import DOMAIN, CONF_CITY, CONF_DISTRICT, CITY_MAP
from .api import CWAOpenDataAPI

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.WEATHER]
SCAN_INTERVAL = timedelta(minutes=60)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up CWA Weather from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    config = entry.data
    api_token = config.get(CONF_API_TOKEN)
    city = config.get(CONF_CITY)
    district = config.get(CONF_DISTRICT)
    
    # 取得對應的 Data ID
    data_id = CITY_MAP.get(city)
    
    if not data_id:
        _LOGGER.error(f"Cannot find Data ID for city: {city}")
        return False

    api = CWAOpenDataAPI(api_token)

    async def async_update_data():
        """Fetch data from API."""
        # 這裡呼叫 API 抓取資料
        data = await api.get_weather_data(data_id, district)
        if not data:
            raise UpdateFailed("Error fetching data from CWA")
        # 解析資料
        parsed_data = api.parse_data(data)
        if not parsed_data:
             raise UpdateFailed("Error parsing data from CWA")
        return parsed_data

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"cwa_weather_{city}_{district}",
        update_method=async_update_data,
        update_interval=SCAN_INTERVAL,
    )

    # 關鍵步驟：
    # 1. 在載入平台之前，先進行第一次資料抓取。如果失敗會拋出 ConfigEntryNotReady，讓 HA 稍後重試。
    await coordinator.async_config_entry_first_refresh()

    # 2. 將 coordinator 存入 hass.data，這就是 weather.py 需要讀取的來源
    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "city": city,
        "district": district
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok