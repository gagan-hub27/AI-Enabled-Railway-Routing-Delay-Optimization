import pandas as pd
from network import RailwayNetwork, Station, TrackSegment

def load_network(station_file, segment_file) -> RailwayNetwork:
    net = RailwayNetwork()
    stations_df = pd.read_csv(station_file)
    for _, row in stations_df.iterrows():
        st = Station(row['station_id'], row['station_name'], attributes=row.to_dict())
        net.add_station(st)

    seg_df = pd.read_csv(segment_file)
    seg_df.columns = seg_df.columns.str.strip()
    for _, row in seg_df.iterrows():
        seg = TrackSegment(
            row['from_station_id'],
            row['to_station_id'],
            length=row['length_km'],
            capacity=row['capacity'],
            speed_limit=row['speed_limit_kmph'],
            attributes=row.to_dict()
        )
        net.add_segment(seg)
    return net

def load_schedule(schedule_file) -> pd.DataFrame:
    return pd.read_csv(schedule_file)

def load_delay_history(delay_file) -> pd.DataFrame:
    return pd.read_csv(delay_file)
