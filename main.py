import os
import shutil
import psycopg as psycopg2
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv
from mapreduce import run_mapreduce

load_dotenv()
app = FastAPI(title="Secure Cloud Log Analyzer")
security = HTTPBasic()
DATABASE_URL = os.getenv("DATABASE_URL")

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

@app.on_event("startup")
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS log_metrics (
            id SERIAL PRIMARY KEY,
            metric_type VARCHAR(50),
            metric_key VARCHAR(50),
            metric_value INT
        );
    """)
    conn.commit()
    cursor.close()
    conn.close()

def authenticate_admin(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != os.getenv("ADMIN_USERNAME") or credentials.password != os.getenv("ADMIN_PASSWORD"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

@app.post("/api/upload-log/")
def upload_log(file: UploadFile = File(...), admin: str = Depends(authenticate_admin)):
    temp_file_path = f"temp_{file.filename}"
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        analysis_results = run_mapreduce(temp_file_path)
        conn = get_db_connection()
        cursor = conn.cursor()
        for key, value in analysis_results:
            metric_type = "HTTP_ERROR" if "HTTP" in key else "PEAK_HOUR"
            cursor.execute(
                "INSERT INTO log_metrics (metric_type, metric_key, metric_value) VALUES (%s, %s, %s)",
                (metric_type, key, value)
            )
        conn.commit()
        cursor.close()
        conn.close()
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            
    return {"status": "Success", "results": analysis_results}

@app.get("/api/dashboard/")
def get_dashboard_metrics(admin: str = Depends(authenticate_admin)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT metric_type, metric_key, SUM(metric_value) FROM log_metrics GROUP BY metric_type, metric_key")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    
    dashboard_data = {"HTTP_ERRORS": {}, "PEAK_TRAFFIC_HOURS": {}}
    for row in rows:
        m_type, key, total = row
        if m_type == "HTTP_ERROR":
            dashboard_data["HTTP_ERRORS"][key] = total
        else:
            dashboard_data["PEAK_TRAFFIC_HOURS"][key] = total
            
    return dashboard_data

@app.get("/", response_class=HTMLResponse)
def index():
    return "<h1>Secure Cloud Log Analyzer API is running. Append /docs to the URL to interact.</h1>"