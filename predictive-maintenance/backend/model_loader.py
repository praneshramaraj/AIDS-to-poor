"""
Model loader and prediction utilities.
"""

import joblib
import numpy as np
import os

MODEL_DIR = os.path.dirname(__file__)

model = joblib.load(os.path.join(MODEL_DIR, 'trained_model.pkl'))
scaler = joblib.load(os.path.join(MODEL_DIR, 'scaler.pkl'))
feature_columns = joblib.load(os.path.join(MODEL_DIR, 'feature_columns.pkl'))

ERROR_TYPES = {'Mechanical': 0, 'Electrical': 1, 'Thermal': 2, 'Vibration': 3, 'Pressure': 4}
LOCATIONS = {'Compressor': 0, 'Turbine': 1, 'Bearing': 2, 'Rotor': 3, 'Combustor': 4}


def predict_rul(sensor_data: list, error_type: str, error_location: str, human_error: int) -> dict:
    """
    Predict Remaining Useful Life given inputs.
    sensor_data: list of 24 floats (3 op_settings + 21 sensors)
    """
    error_type_code = ERROR_TYPES.get(error_type, 0)
    error_location_code = LOCATIONS.get(error_location, 0)

    # Estimate repair cost based on simple heuristic
    base_cost = 5000 + error_type_code * 1000 + (1 - human_error) * 2000
    repair_cost = round(base_cost + np.random.normal(0, 300), 2)

    features = np.array(sensor_data + [error_type_code, error_location_code, human_error, repair_cost]).reshape(1, -1)
    features_scaled = scaler.transform(features)

    predicted_rul = float(model.predict(features_scaled)[0])
    predicted_rul = max(0, round(predicted_rul, 1))

    # Risk level
    if predicted_rul > 50:
        risk_level = 'Safe'
    elif predicted_rul >= 20:
        risk_level = 'Warning'
    else:
        risk_level = 'Critical'

    return {
        'predicted_days_to_failure': predicted_rul,
        'risk_level': risk_level,
        'estimated_cost': round(repair_cost, 2),
        'error_type': error_type,
        'error_location': error_location,
        'human_error': bool(human_error),
    }


def get_risk_color(risk_level: str) -> str:
    return {'Safe': '#22c55e', 'Warning': '#f97316', 'Critical': '#ef4444'}.get(risk_level, '#6b7280')
