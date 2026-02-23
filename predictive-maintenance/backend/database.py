"""
In-memory database with simulated machine data, failure history, and predictions.
"""

import json
import os
import random
import datetime
import numpy as np

DATA_DIR = os.path.dirname(__file__)

ERROR_TYPES = ['Mechanical', 'Electrical', 'Thermal', 'Vibration', 'Pressure']
LOCATIONS = ['Compressor', 'Turbine', 'Bearing', 'Rotor', 'Combustor']

# Load sample machine data if available
def _load_sample_machines():
    path = os.path.join(DATA_DIR, 'sample_machines.json')
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
        return data[:20]  # Use first 20 machines
    return []

# Generate simulated machines
def _generate_machines():
    sample = _load_sample_machines()
    machines = []
    for i in range(1, 21):
        rul = random.uniform(5, 120)
        if rul > 50:
            risk = 'Safe'
        elif rul >= 20:
            risk = 'Warning'
        else:
            risk = 'Critical'

        error_type = random.choice(ERROR_TYPES)
        location = random.choice(LOCATIONS)
        human_err = random.choice([0, 0, 0, 0, 1])  # 20% chance
        cost = round(5000 + (150 - rul) * 45 + random.gauss(0, 400), 2)

        machines.append({
            'machine_id': i,
            'name': f'Machine-{i:03d}',
            'predicted_days_to_failure': round(rul, 1),
            'risk_level': risk,
            'error_type': error_type,
            'error_location': location,
            'human_error': bool(human_err),
            'estimated_repair_cost': max(500, cost),
            'last_prediction': datetime.datetime.now().isoformat(),
            'status': 'Active',
            'sensor_data': [round(random.uniform(0, 1), 4) for _ in range(24)],
        })
    return machines


# Generate past failures
def _generate_failures():
    failures = []
    for _ in range(50):
        mid = random.randint(1, 20)
        days_ago = random.randint(1, 365)
        failure_date = (datetime.datetime.now() - datetime.timedelta(days=days_ago)).strftime('%Y-%m-%d')
        error_type = random.choice(ERROR_TYPES)
        location = random.choice(LOCATIONS)
        cost = round(random.uniform(2000, 20000), 2)
        predicted_days = round(random.uniform(1, 60), 1)
        failures.append({
            'id': len(failures) + 1,
            'machine_id': mid,
            'machine_name': f'Machine-{mid:03d}',
            'failure_date': failure_date,
            'error_type': error_type,
            'error_location': location,
            'repair_cost': cost,
            'predicted_days_before_failure': predicted_days,
            'human_error': random.choice([True, False]),
        })
    failures.sort(key=lambda x: x['failure_date'], reverse=True)
    return failures


# Generate RUL trend data for each machine
def _generate_rul_trends():
    trends = {}
    for mid in range(1, 21):
        points = []
        rul = random.uniform(80, 200)
        for day in range(30):
            rul -= random.uniform(0.5, 4.0)
            rul = max(0, rul)
            date = (datetime.datetime.now() - datetime.timedelta(days=29 - day)).strftime('%Y-%m-%d')
            points.append({'date': date, 'rul': round(rul, 1)})
        trends[mid] = points
    return trends


# Initialize data
MACHINES = _generate_machines()
FAILURES = _generate_failures()
RUL_TRENDS = _generate_rul_trends()
PREDICTIONS = []


def get_all_machines():
    return MACHINES


def get_machine(machine_id: int):
    for m in MACHINES:
        if m['machine_id'] == machine_id:
            return m
    return None


def get_machines_for_worker(machine_ids: list):
    return [m for m in MACHINES if m['machine_id'] in machine_ids]


def get_at_risk_machines(threshold=20):
    return [m for m in MACHINES if m['predicted_days_to_failure'] < threshold]


def get_total_repair_cost():
    return round(sum(m['estimated_repair_cost'] for m in MACHINES), 2)


def get_failures(machine_id=None, error_type=None, date_from=None, date_to=None):
    result = FAILURES
    if machine_id:
        result = [f for f in result if f['machine_id'] == machine_id]
    if error_type:
        result = [f for f in result if f['error_type'] == error_type]
    if date_from:
        result = [f for f in result if f['failure_date'] >= date_from]
    if date_to:
        result = [f for f in result if f['failure_date'] <= date_to]
    return result


def get_machine_failures(machine_id: int):
    return [f for f in FAILURES if f['machine_id'] == machine_id]


def get_rul_trend(machine_id: int):
    return RUL_TRENDS.get(machine_id, [])


def add_prediction(prediction: dict):
    PREDICTIONS.append(prediction)
    # Update machine data
    mid = prediction.get('machine_id')
    for m in MACHINES:
        if m['machine_id'] == mid:
            m['predicted_days_to_failure'] = prediction['predicted_days_to_failure']
            m['risk_level'] = prediction['risk_level']
            m['estimated_repair_cost'] = prediction['estimated_cost']
            m['error_type'] = prediction['error_type']
            m['error_location'] = prediction['error_location']
            m['human_error'] = prediction['human_error']
            m['last_prediction'] = datetime.datetime.now().isoformat()
            break
    return prediction


def get_recent_predictions(limit=10):
    return PREDICTIONS[-limit:]


def get_dashboard_stats():
    total = len(MACHINES)
    at_risk = len(get_at_risk_machines())
    total_cost = get_total_repair_cost()
    recent = get_recent_predictions(5)
    return {
        'total_machines': total,
        'machines_at_risk': at_risk,
        'total_projected_cost': total_cost,
        'recent_predictions': recent,
    }
