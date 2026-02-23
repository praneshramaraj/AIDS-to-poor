"""
FastAPI Backend for Predictive Maintenance Web Application.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os

import database as db
import auth

app = FastAPI(title="Predictive Maintenance API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Check if model files exist
MODEL_AVAILABLE = os.path.exists(os.path.join(os.path.dirname(__file__), 'trained_model.pkl'))

if MODEL_AVAILABLE:
    import model_loader


# === Pydantic Models ===

class LoginRequest(BaseModel):
    username: str
    password: str


class PredictRequest(BaseModel):
    machine_id: int
    sensor_data: list[float]
    error_type: str
    error_location: str
    human_error: int


# === Auth Endpoints ===

@app.post("/api/auth/login")
def login(req: LoginRequest):
    result = auth.authenticate(req.username, req.password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return result


@app.get("/api/auth/me")
def get_me(request: Request):
    user = auth.get_current_user(request)
    return user


# === Dashboard ===

@app.get("/api/dashboard")
def get_dashboard(request: Request):
    user = auth.get_current_user(request)
    stats = db.get_dashboard_stats()
    if user['role'] == 'worker':
        assigned = user.get('assigned_machines', [])
        worker_machines = db.get_machines_for_worker(assigned)
        at_risk = [m for m in worker_machines if m['predicted_days_to_failure'] < 20]
        stats['total_machines'] = len(worker_machines)
        stats['machines_at_risk'] = len(at_risk)
        stats['total_projected_cost'] = round(sum(m['estimated_repair_cost'] for m in worker_machines), 2)
    return stats


# === Machine Endpoints ===

@app.get("/api/machines")
def get_machines(request: Request):
    user = auth.get_current_user(request)
    if user['role'] == 'worker':
        assigned = user.get('assigned_machines', [])
        return db.get_machines_for_worker(assigned)
    return db.get_all_machines()


@app.get("/api/machines/{machine_id}")
def get_machine(machine_id: int, request: Request):
    auth.get_current_user(request)
    machine = db.get_machine(machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine


@app.get("/api/machines/{machine_id}/failures")
def get_machine_failures(machine_id: int, request: Request):
    auth.get_current_user(request)
    return db.get_machine_failures(machine_id)


@app.get("/api/machines/{machine_id}/rul-trend")
def get_rul_trend(machine_id: int, request: Request):
    auth.get_current_user(request)
    return db.get_rul_trend(machine_id)


# === Failures ===

@app.get("/api/failures")
def get_failures(
    request: Request,
    machine_id: Optional[int] = None,
    error_type: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
):
    auth.get_current_user(request)
    return db.get_failures(machine_id, error_type, date_from, date_to)


# === Prediction ===

@app.post("/api/predict")
def predict(req: PredictRequest, request: Request):
    auth.get_current_user(request)

    if MODEL_AVAILABLE:
        result = model_loader.predict_rul(
            sensor_data=req.sensor_data,
            error_type=req.error_type,
            error_location=req.error_location,
            human_error=req.human_error,
        )
    else:
        # Fallback: simulated prediction if model not trained yet
        import random
        rul = round(random.uniform(5, 120), 1)
        risk = 'Safe' if rul > 50 else ('Warning' if rul >= 20 else 'Critical')
        result = {
            'predicted_days_to_failure': rul,
            'risk_level': risk,
            'estimated_cost': round(random.uniform(2000, 15000), 2),
            'error_type': req.error_type,
            'error_location': req.error_location,
            'human_error': bool(req.human_error),
        }

    result['machine_id'] = req.machine_id
    db.add_prediction(result)
    return result


# === Health Check ===

@app.get("/api/health")
def health():
    return {"status": "ok", "model_loaded": MODEL_AVAILABLE}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
