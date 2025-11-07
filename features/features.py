from typing import Tuple
import pandas as pd
import numpy as np
from network import RailwayNetwork

def build_features(
    schedule_df: pd.DataFrame,
    delay_df: pd.DataFrame,
    network: RailwayNetwork
) -> Tuple[pd.DataFrame, pd.Series]:
    print("schedule_df columns:", schedule_df.columns.tolist())
    print("delay_df columns   :", delay_df.columns.tolist())

    schedule_df.columns = schedule_df.columns.str.strip()
    delay_df.columns    = delay_df.columns.str.strip()

    if 'station_id' not in schedule_df.columns:
        if 'origin_station_id' in schedule_df.columns:
            schedule_df = schedule_df.rename(columns={'origin_station_id':'station_id'})
        elif 'stop_station_id' in schedule_df.columns:
            schedule_df = schedule_df.rename(columns={'stop_station_id':'station_id'})
    if 'station_id' not in delay_df.columns:
        if 'stop_station_id' in delay_df.columns:
            delay_df = delay_df.rename(columns={'stop_station_id':'station_id'})
    if 'train_id' not in schedule_df.columns and 'train' in schedule_df.columns:
        schedule_df = schedule_df.rename(columns={'train':'train_id'})
    if 'train_id' not in delay_df.columns and 'train' in delay_df.columns:
        delay_df = delay_df.rename(columns={'train':'train_id'})

    required = ['train_id','station_id']
    for name, df in [('schedule_df', schedule_df), ('delay_df', delay_df)]:
        missing = [k for k in required if k not in df.columns]
        if missing:
            raise KeyError(f"{name} missing required column(s): {missing}. Columns: {df.columns.tolist()}")

    df = schedule_df.merge(delay_df, how='left', on=required)
    df['delay'] = (
        pd.to_datetime(df['actual_arrival']) - pd.to_datetime(df['scheduled_arrival'])
    ).dt.total_seconds() / 60.0
    df['delay'] = df['delay'].fillna(0)

    df['hour_of_day']   = pd.to_datetime(df['scheduled_arrival']).dt.hour
    df['day_of_week']   = pd.to_datetime(df['scheduled_arrival']).dt.dayofweek
    df['upstream_delay'] = df.groupby('train_id')['delay'].shift(1).fillna(0)

    X = df[['hour_of_day','day_of_week','upstream_delay']]
    y = df['delay']
    return X, y
