import os
import pandas as pd

def create_data_folder(folder="data"):
    os.makedirs(folder, exist_ok=True)
    return folder

def save_csv(folder, filename, df):
    path = os.path.join(folder, filename)
    df.to_csv(path, index=False)
    print(f"Created {path}")

def main():
    folder = create_data_folder("data")

    # stations.csv
    stations_df = pd.DataFrame({
        "station_id": ["S100","S101","S102","S103","S104"],
        "station_name": ["Station_0","Station_1","Station_2","Station_3","Station_4"],
        "latitude": [29.5,30.1,30.8,31.2,31.5],
        "longitude": [74.5,75.0,74.8,75.4,74.9],
        "platforms": [4,3,5,2,6]
    })
    save_csv(folder, "stations.csv", stations_df)

    # segments.csv
    segments_df = pd.DataFrame({
        "from_station_id": ["S100","S101","S102","S103","S100"],
        "to_station_id":   ["S101","S102","S103","S104","S102"],
        "length_km":       [50.2,40.8,55.3,35.5,75.0],
        "capacity":        [2,1,3,1,2],
        "speed_limit_kmph": [90,80,100,90,80],
        "track_type":      ["double","single","double","single","double"]
    })
    save_csv(folder, "segments.csv", segments_df)

    # schedule.csv
    schedule_df = pd.DataFrame({
        "train_id":           ["T200","T201","T202"],
        "origin_station":     ["S100","S101","S100"],
        "destination_station":["S103","S104","S104"],
        "departure_time":     ["06:00","07:30","05:45"],
        "arrival_time":       ["08:45","10:15","09:30"],
        "train_type":         ["express","local","express"]
    })
    save_csv(folder, "schedule.csv", schedule_df)

    # predictions.csv
    predictions_df = pd.DataFrame({
        "train_id":        ["T200","T201","T202"],
        "predicted_delay": [12.5,8.3,15.0]
    })
    save_csv(folder, "predictions.csv", predictions_df)

    # plan.csv
    plan_df = pd.DataFrame({
        "train_id":     ["T200","T201","T202"],
        "route_choice": ["Route_A","Route_B","Route_C"],
        "optimal_route": ["","", ""]
    })
    save_csv(folder, "plan.csv", plan_df)

if __name__ == "__main__":
    main()
