# Forecast endpoint of Open-Meteo, free without a
# key for non-commercial use. It also returns the
# recent past, so one call covers both.
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Centre of Sofia; the city is small enough
# for one weather point.
LATITUDE = 42.6977
LONGITUDE = 23.3219

# Hourly variables, in the order of the response.
HOURLY_VARIABLES = ("temperature_2m", "precipitation", "wind_speed_10m")

# Most days of the past the endpoint returns.
PAST_DAYS = 92
# Days ahead, the horizon of the K4 forecast.
FORECAST_DAYS = 7
