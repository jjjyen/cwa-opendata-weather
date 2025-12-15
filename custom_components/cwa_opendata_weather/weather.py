import logging
from homeassistant.components.weather import (
    WeatherEntity,
    WeatherEntityFeature,
    ATTR_FORECAST_TIME,
    ATTR_FORECAST_TEMP,
    ATTR_FORECAST_TEMP_LOW, # 新增
    ATTR_FORECAST_CONDITION,
    ATTR_FORECAST_PRECIPITATION_PROBABILITY,
    ATTR_FORECAST_HUMIDITY,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, ATTRIBUTION

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(
    hass: HomeAssistant, 
    entry: ConfigEntry, 
    async_add_entities: AddEntitiesCallback
) -> None:
    """Add a weather entity from a config_entry."""
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]
    city = data["city"]
    district = data["district"]

    async_add_entities([CwaWeatherEntity(coordinator, city, district, entry.entry_id)], False)


class CwaWeatherEntity(CoordinatorEntity, WeatherEntity):
    """Representation of a weather condition."""

    _attr_has_entity_name = True
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_attribution = ATTRIBUTION
    
    _attr_supported_features = WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY

    def __init__(self, coordinator, city, district, entry_id):
        """Initialize the weather entity."""
        super().__init__(coordinator)
        self._city = city
        self._district = district
        self._attr_unique_id = f"{entry_id}"
        self._attr_name = None 
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry_id)},
            "name": f"{city} {district}",
            "manufacturer": "CWA OpenData",
            "model": "Weather API V1",
        }

    @property
    def condition(self):
        if not self.coordinator.data:
            return None
        return self._map_condition(self.coordinator.data["current"].get("condition"))

    @property
    def native_temperature(self):
        if not self.coordinator.data:
            return None
        return self.coordinator.data["current"].get("temperature")

    @property
    def humidity(self):
        if not self.coordinator.data:
            return None
        return self.coordinator.data["current"].get("humidity")

    async def async_forecast_daily(self):
        """Return the daily forecast."""
        if not self.coordinator.data:
            return []
        
        forecast_data = []
        daily_list = self.coordinator.data.get("daily", [])
        
        for item in daily_list:
            forecast_data.append({
                ATTR_FORECAST_TIME: item["datetime"],
                
                # 日預報：TEMP 代表最高溫，TEMP_LOW 代表最低溫
                ATTR_FORECAST_TEMP: item["temperature_high"], 
                ATTR_FORECAST_TEMP_LOW: item["temperature_low"],
                
                ATTR_FORECAST_CONDITION: self._map_condition(item["condition"]),
                ATTR_FORECAST_PRECIPITATION_PROBABILITY: item["precipitation_probability"],
                ATTR_FORECAST_HUMIDITY: item["humidity"],
            })
        return forecast_data

    async def async_forecast_hourly(self):
        """Return the hourly (actually 3-hourly) forecast."""
        if not self.coordinator.data:
            return []
            
        forecast_data = []
        hourly_list = self.coordinator.data.get("hourly", [])
        
        for item in hourly_list:
            forecast_data.append({
                ATTR_FORECAST_TIME: item["datetime"],
                
                # 小時預報：通常只顯示該時段氣溫 (TEMP)
                ATTR_FORECAST_TEMP: item["temperature"],
                
                ATTR_FORECAST_CONDITION: self._map_condition(item["condition"]),
                ATTR_FORECAST_PRECIPITATION_PROBABILITY: item["precipitation_probability"],
                ATTR_FORECAST_HUMIDITY: item["humidity"],
            })
        return forecast_data

    def _map_condition(self, wx_string):
        """Map CWA string to HA condition."""
        if not wx_string:
            return None
        wx = str(wx_string).lower()
        
        if "雷" in wx:
            return "lightning-rainy"
        if "雪" in wx:
            return "snowy"
        if "雨" in wx:
            if "豪" in wx or "大" in wx:
                return "pouring"
            return "rainy"
        if "霧" in wx:
            return "fog"
        if "陰" in wx:
            return "cloudy"
        if "雲" in wx:
            if "晴" in wx:
                return "partlycloudy"
            return "cloudy"
        if "晴" in wx:
            return "sunny"
            
        return "exceptional"