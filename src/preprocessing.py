"""Pembersihan dan feature engineering, dipakai notebook dan aplikasi."""
import pandas as pd

NUM_FEATURES = ['days_ahead', 'departure_month', 'departure_day', 'departure_weekday']
CAT_FEATURES = ['destination']
FEATURES = CAT_FEATURES + NUM_FEATURES
TARGET = 'best_price'


def load_raw(path):
    return pd.read_csv(path, sep='|')


def clean(df):
    df = df.copy()
    df['extract_timestamp'] = pd.to_datetime(df['extract_timestamp'])
    df['depart_date'] = pd.to_datetime(df['depart_date'])
    for c in ['origin', 'destination']:
        df[c] = df[c].str.strip().str.upper()
    df = df.dropna().drop_duplicates(['extract_timestamp', 'origin', 'destination', 'depart_date'])
    return df[df['best_price'] > 0]


def add_features(df):
    df = df.copy()
    d, e = df['depart_date'], df['extract_timestamp']
    df['days_ahead'] = (d - e.dt.normalize()).dt.days
    df['departure_month'] = d.dt.month
    df['departure_day'] = d.dt.day
    df['departure_weekday'] = d.dt.dayofweek
    df['departure_quarter'] = d.dt.quarter
    df['extract_month'] = e.dt.month
    df['extract_day'] = e.dt.day
    df['route'] = df['origin'] + '-' + df['destination']
    # snapshot 1 Jan 2023 yang meminta keberangkatan 2024
    df['is_anomaly'] = (d.dt.year == 2024) & (e < '2023-01-02')
    return df
