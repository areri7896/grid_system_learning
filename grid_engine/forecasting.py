
import requests_cache
import pandas as pd
from retry_requests import retry
import openmeteo_requests

# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

def get_solar_forecast(latitude=52.52, longitude=13.41):
    """
    Fetches solar irradiance (GHI) forecast for the next 24 hours.
    Returns a pandas Series of GHI values.
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ["temperature_2m", "shortwave_radiation", "diffuse_radiation", "direct_normal_irradiance"],
        "forecast_days": 1
    }
    
    try:
        responses = openmeteo.weather_api(url, params=params)
        response = responses[0]
        
        # Process hourly data
        hourly = response.Hourly()
        hourly_radiation = hourly.Variables(1).ValuesAsNumpy() # shortwave_radiation (GHI)
        
        hourly_data = {"date": pd.date_range(
            start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
            end = pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
            freq = pd.Timedelta(seconds = hourly.Interval()),
            inclusive = "left"
        )}
        hourly_data["GHI"] = hourly_radiation
        
        df = pd.DataFrame(data = hourly_data)
        return df
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        # Return fallback data (simple curve)
        dates = pd.date_range(start=pd.Timestamp.now(), periods=24, freq='H')
        # Create a simple bell curve
        import numpy as np
        x = np.linspace(0, 24, 24)
        ghi = 1000 * np.exp(-(x-12)**2 / (2*3**2)) # Peaking at noon
        return pd.DataFrame({"date": dates, "GHI": ghi})
