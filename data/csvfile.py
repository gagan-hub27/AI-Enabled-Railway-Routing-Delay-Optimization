import numpy as np
import pandas as pd
import os

# Ensure data folder exists
os.makedirs("data", exist_ok=True)

np.random.seed(42)  # for reproducibility

# 1. Generate stations.csv
n_stations = 10
station_ids = [f"S{100+i}" for i in range(n_stations)]
station_names = [f"Station_{i}" for i in range(n_stations)]
latitudes = np.random.uniform(29.0, 32.0, size=n_stations)
longitudes = np.random.uniform(74.0, 77.0, size=n_stations)
platforms = np.random.randint(2, 8, size=n_stations)

stations_df = pd.DataFrame({
    "station_id": station_ids,
    "station_name": station_names,
    "latitude": latitudes,
    "longitude": longitudes,
    "platforms": platforms
})
stations_df.to_csv("data/stations.csv", index=False)

# 2. Generate segments.csv
n_segments = n_stations - 1
from_ids = station_ids[:-1]
to_ids = station_ids[1:]
length_km = np.random.uniform(20.0, 80.0, size=n_segments)
capacity = np.random.randint(1, 4, size=n_segments)
speed_limit = np.random.choice([80, 90, 100, 110], size=n_segments)

segments_df = pd.DataFrame({
    "from_station_id": from_ids,
    "to_station_id": to_ids,
    "length_km": length_km,
    "capacity": capacity,
    "speed_limit_kmph": speed_limit,
    "track_type": ["double" if cap > 1 else "single" for cap in capacity]
})
segments_df.to_csv("data/segments.csv", index=False)

# 3. Generate schedule.csv
n_trains = 5
train_ids = [f"T{200+i}" for i in range(n_trains)]
origins = np.random.choice(station_ids[:-2], size=n_trains)
destinations = np.random.choice(station_ids[2:], size=n_trains)
departure_times = pd.to_datetime("2025-11-10 06:00") + pd.to_timedelta(np.random.randint(0, 720, size=n_trains), unit="m")
arrival_times = departure_times + pd.to_timedelta(np.random.randint(90, 300, size=n_trains), unit="m")
stops_list = [f"{orig}|{dest}" for orig, dest in zip(origins, destinations)]
train_types = np.random.choice(["express", "local", "freight"], size=n_trains)

schedule_df = pd.DataFrame({
    "train_id": train_ids,
    "origin_station_id": origins,
    "destination_station_id": destinations,
    "departure_time": departure_times.strftime("%H:%M"),
    "arrival_time": arrival_times.strftime("%H:%M"),
    "stops": stops_list,
    "train_type": train_types
})
schedule_df.to_csv("data/schedule.csv", index=False)

# 4. Generate delay_history.csv
records = []
for train_id, stop in zip(train_ids, stops_list):
    for _ in range(3):  # simulate 3 stop events per train
        station = np.random.choice(station_ids)
        scheduled_arrival = pd.to_datetime("2025-11-10") + pd.to_timedelta(np.random.randint(300, 600), unit="m")
        delay_minutes = np.random.randint(0, 60)
        actual_arrival = scheduled_arrival + pd.to_timedelta(delay_minutes, unit="m")
        cause = np.random.choice(["signal_failure", "weather", "maintenance", "other"])
        records.append({
            "train_id": train_id,
            "station_id": station,
            "scheduled_arrival": scheduled_arrival.strftime("%Y-%m-%d %H:%M"),
            "actual_arrival": actual_arrival.strftime("%Y-%m-%d %H:%M"),
            "delay_minutes": delay_minutes,
            "date": scheduled_arrival.date().isoformat(),
            "cause": cause
        })

delay_df = pd.DataFrame(records)
delay_df.to_csv("data/delay_history.csv", index=False)

# 5. Generate predictions.csv
predictions_df = pd.DataFrame({
    "train_id": train_ids,
    "predicted_delay": np.random.uniform(5, 25, size=n_trains).round(1)
})
predictions_df.to_csv("data/predictions.csv", index=False)

# 6. Generate plan.csv (uses 'optimal_route' column for dashboard compatibility)
routes = ["Route_A", "Route_B", "Route_C"]
plan_df = pd.DataFrame({
    "train_id": train_ids,
    "optimal_route": np.random.choice(routes, size=n_trains)
})
plan_df.to_csv("data/plan.csv", index=False)

print("✅ Generated CSV files in the data/ folder:")
print("   - stations.csv")
print("   - segments.csv")
print("   - schedule.csv")
print("   - delay_history.csv")
print("   - predictions.csv")
print("   - plan.csv")


