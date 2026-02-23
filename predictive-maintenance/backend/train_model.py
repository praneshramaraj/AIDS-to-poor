"""
Train a Random Forest Regressor on NASA C-MAPSS FD001 dataset.
Predicts Remaining Useful Life (RUL / days to failure).
Exports trained_model.pkl and scaler.pkl.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import joblib
import os

# === 1. Load Dataset ===
DATASET_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'train_FD001.txt')

columns = ['machine_id', 'cycle'] + [f'op_setting_{i}' for i in range(1, 4)] + [f'sensor_{i}' for i in range(1, 22)]

df = pd.read_csv(DATASET_PATH, sep=r'\s+', header=None, names=columns)

print(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"Unique machines: {df['machine_id'].nunique()}")

# === 2. Compute RUL (Remaining Useful Life) ===
max_cycles = df.groupby('machine_id')['cycle'].max().reset_index()
max_cycles.columns = ['machine_id', 'max_cycle']
df = df.merge(max_cycles, on='machine_id')
df['rul'] = df['max_cycle'] - df['cycle']

# === 3. Simulate Additional Fields ===
np.random.seed(42)

# Error types based on sensor patterns
error_types = ['Mechanical', 'Electrical', 'Thermal', 'Vibration', 'Pressure']
df['error_type_code'] = pd.cut(
    df['sensor_11'],
    bins=5,
    labels=[0, 1, 2, 3, 4]
).astype(int)
df['error_type'] = df['error_type_code'].map(dict(enumerate(error_types)))

# Error locations
locations = ['Compressor', 'Turbine', 'Bearing', 'Rotor', 'Combustor']
df['error_location_code'] = pd.cut(
    df['sensor_7'],
    bins=5,
    labels=[0, 1, 2, 3, 4]
).astype(int)
df['error_location'] = df['error_location_code'].map(dict(enumerate(locations)))

# Human error flag
df['human_error'] = (np.random.random(len(df)) < 0.15).astype(int)

# Repair cost (inversely related to RUL, with noise)
base_cost = 5000
df['repair_cost'] = np.clip(
    base_cost + (200 - df['rul']) * 50 + np.random.normal(0, 500, len(df)),
    500, 25000
).round(2)

# === 4. Feature Engineering ===
feature_cols = (
    [f'op_setting_{i}' for i in range(1, 4)] +
    [f'sensor_{i}' for i in range(1, 22)] +
    ['error_type_code', 'error_location_code', 'human_error', 'repair_cost']
)

X = df[feature_cols].values
y = df['rul'].values

# === 5. Scale Features ===
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# === 6. Split & Train ===
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

print("Training Random Forest Regressor...")
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=15,
    min_samples_split=5,
    random_state=42,
    n_jobs=-1
)
model.fit(X_train, y_train)

# === 7. Evaluate ===
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
print(f"\nModel Performance:")
print(f"  MAE: {mae:.2f} days")
print(f"  Mean RUL: {y.mean():.1f} days")

# Feature importance
importances = model.feature_importances_
top_features = sorted(zip(feature_cols, importances), key=lambda x: -x[1])[:10]
print(f"\nTop 10 Feature Importances:")
for name, imp in top_features:
    print(f"  {name}: {imp:.4f}")

# === 8. Export ===
output_dir = os.path.dirname(__file__)
joblib.dump(model, os.path.join(output_dir, 'trained_model.pkl'))
joblib.dump(scaler, os.path.join(output_dir, 'scaler.pkl'))

# Save feature column mapping
joblib.dump(feature_cols, os.path.join(output_dir, 'feature_columns.pkl'))

# Save sample data for initial database seeding
sample_machines = df.groupby('machine_id').last().reset_index()
sample_machines[['machine_id', 'rul', 'error_type', 'error_location', 'human_error', 'repair_cost'] + feature_cols].to_json(
    os.path.join(output_dir, 'sample_machines.json'), orient='records'
)

print(f"\n✅ Model exported: trained_model.pkl, scaler.pkl, feature_columns.pkl")
print(f"✅ Sample data exported: sample_machines.json")
