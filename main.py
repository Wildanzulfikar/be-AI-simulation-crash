from fastapi import FastAPI, HTTPException

from app.database import check_database_connection

from app.routers.auth import router as auth_router
from app.routers.case import router as case_router
from app.routers.evidence import router as evidence_router
from app.routers.report import router as report_router

app = FastAPI(title="AI Simulation Crash API")

app.include_router(auth_router)
app.include_router(case_router)
app.include_router(evidence_router)
app.include_router(report_router)

@app.get("/")
def read_root():
    return {"message": "Halo Dunia!"}


@app.get("/health/database")
def database_health_check():
    try:
        return check_database_connection()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        ) from exc