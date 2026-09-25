import requests
import pandas as pd


def get_banner_summit_precip(start_date="2024-01-01", end_date="2026-09-25", site='312:ID:SNTL'):
    url = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data"
    params = {
        "stationTriplets": site, #312:ID:SNTL
        "elements": "PREC",
        "duration": "HOURLY",
        "beginDate": start_date,
        "endDate": end_date,
    }

    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    values = data[0]["data"][0]["values"]
    df = pd.DataFrame(values)
    df["datetime"] = pd.to_datetime(df["date"])
    df = df.set_index("datetime")[["value"]].rename(columns={"value": "PREC"})
    return df.sort_index()

site = '312:ID:SNTL'

df = get_banner_summit_precip("2024-01-01", "2026-09-25", site)
df.to_csv('bannerSummit_raw.csv')
print(df.head(50))