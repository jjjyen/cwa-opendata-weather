import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_API_TOKEN
from homeassistant.core import callback
from .const import DOMAIN, CONF_CITY, CONF_DISTRICT, CITY_MAP, DISTRICT_MAP

class CWAWeatherConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for CWA Weather."""
    
    VERSION = 1

    def __init__(self):
        self.data = {}

    async def async_step_user(self, user_input=None):
        """Step 1: Input API Token."""
        errors = {}
        if user_input is not None:
            self.data[CONF_API_TOKEN] = user_input[CONF_API_TOKEN]
            return await self.async_step_city()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_API_TOKEN): str,
            }),
            errors=errors,
        )

    async def async_step_city(self, user_input=None):
        """Step 2: Select City from Hardcoded List."""
        errors = {}
        if user_input is not None:
            self.data[CONF_CITY] = user_input[CONF_CITY]
            return await self.async_step_district()

        # Get list of cities from const.py
        cities = list(CITY_MAP.keys())

        return self.async_show_form(
            step_id="city",
            data_schema=vol.Schema({
                vol.Required(CONF_CITY, default=cities[0]): vol.In(cities),
            }),
            errors=errors,
        )

    async def async_step_district(self, user_input=None):
        """Step 3: Select District from Hardcoded List based on City."""
        errors = {}
        city = self.data.get(CONF_CITY)
        
        # Get districts for the selected city
        districts = DISTRICT_MAP.get(city, [])

        if user_input is not None:
            self.data[CONF_DISTRICT] = user_input[CONF_DISTRICT]
            
            # Create a unique ID to prevent duplicates (City-District)
            unique_id = f"{self.data[CONF_CITY]}-{self.data[CONF_DISTRICT]}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()
            
            return self.async_create_entry(
                title=f"{self.data[CONF_CITY]} {self.data[CONF_DISTRICT]}", 
                data=self.data
            )

        return self.async_show_form(
            step_id="district",
            data_schema=vol.Schema({
                vol.Required(CONF_DISTRICT, default=districts[0] if districts else ""): vol.In(districts),
            }),
            errors=errors,
        )