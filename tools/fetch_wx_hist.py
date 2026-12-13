# 学習用: 唐橋付近の過去の日ごとの天気(Open-Meteo 過去データ)を保存する(1回だけ動かす用)
import json, urllib.request, csv
U = ("https://archive-api.open-meteo.com/v1/archive?latitude=34.99&longitude=135.91"
     "&start_date=2002-01-01&end_date=2026-12-10&timezone=Asia%2FTokyo&wind_speed_unit=ms"
     "&daily=temperature_2m_mean,temperature_2m_max,temperature_2m_min,wind_speed_10m_mean,wind_speed_10m_max,shortwave_radiation_sum,precipitation_sum,cloud_cover_mean")
j = json.load(urllib.request.urlopen(urllib.request.Request(U, headers={"User-Agent": "biwako-fishing/0.1"}), timeout=180))
d = j["daily"]; keys = [k for k in d if k != "time"]
with open("data/history/wx_daily_karahashi.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date"] + keys)
    for i, t in enumerate(d["time"]):
        w.writerow([t] + [d[k][i] for k in keys])
print("rows", len(d["time"]))
