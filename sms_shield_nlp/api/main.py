"""
==============================================================================
SMS SHIELD — FASTAPI BACKEND SERVER (MOBILE APP REST API)
==============================================================================
Connects the Android/Flutter SMS Replacement App to our 4-Lab NLP Engine:
  - POST /api/v1/analyze        : Real-time single SMS fraud analysis (<15ms)
  - POST /api/v1/analyze/batch  : Bulk scan for existing SMS inbox on first launch
  - POST /api/v1/feedback       : User "Report Scam / Mark Safe" active learning log
  - GET  /api/v1/stats          : Protection Dashboard stats + model metrics
  - GET  /health                : Server & model health check
  - GET  /docs                  : Interactive Swagger UI for live testing

Run server:
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
==============================================================================
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nlp_engine.fusion_engine import SMSShieldAnalyzer


ARTIFACTS_DIR = ROOT / "artifacts"
FEEDBACK_LOG = ROOT / "data" / "user_feedback.jsonl"

app = FastAPI(
    title="SMS Shield NLP API (AIE241 Project)",
    description=(
        "Egyptian & Arabic SMS Fraud Detection API powered by a 4-Lab NLP Pipeline: "
        "Lab 1 (Inspector & NER), Lab 2 (Regex Shield), Lab 3 (TF-IDF Word+Char N-Grams), "
        "and Lab 4 (Pure-NumPy Word2Vec SGNS Embeddings)."
    ),
    version="1.0.0",
)

# Allow mobile emulator / local network / web dashboard requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer: Optional[SMSShieldAnalyzer] = None
runtime_stats = {
    "total_analyzed": 0,
    "status_counts": Counter(),
    "scam_category_counts": Counter(),
    "feedback_count": 0,
    "started_at": datetime.now(timezone.utc).isoformat(),
}


def get_analyzer() -> SMSShieldAnalyzer:
    global analyzer
    if analyzer is None:
        if not (ARTIFACTS_DIR / "lab3_tfidf_model.joblib").exists():
            raise HTTPException(
                status_code=503,
                detail="Models not trained yet. Run `python train_models.py` first.",
            )
        analyzer = SMSShieldAnalyzer.load(ARTIFACTS_DIR)
    return analyzer


@app.on_event("startup")
def load_models_on_startup() -> None:
    if (ARTIFACTS_DIR / "lab3_tfidf_model.joblib").exists():
        get_analyzer()


# ----------------------------------------------------------------------
# Pydantic Request / Response Schemas
# ----------------------------------------------------------------------
class SMSAnalyzeRequest(BaseModel):
    sender: str = Field(default="", description="Phone number or Sender ID (e.g. 01098765432 or CIB)")
    body: str = Field(..., min_length=1, description="Raw SMS message text in Arabic/Egyptian or English")


class BatchSMSRequest(BaseModel):
    messages: List[SMSAnalyzeRequest] = Field(..., min_length=1, max_length=200)


class FeedbackRequest(BaseModel):
    sender: str = ""
    body: str = Field(..., min_length=1)
    user_label: str = Field(..., pattern="^(SCAM|SAFE)$", description="User correction: SCAM or SAFE")
    notes: Optional[str] = None


# ----------------------------------------------------------------------
# Endpoints
# ----------------------------------------------------------------------
@app.get("/health")
def health_check() -> Dict[str, Any]:
    loaded = (ARTIFACTS_DIR / "lab3_tfidf_model.joblib").exists()
    return {
        "status": "ok" if loaded else "models_missing",
        "models_ready": loaded,
        "engine": "4-Lab Hybrid NLP Pipeline (Lab 1 + Lab 2 + Lab 3 + Lab 4)",
    }


@app.post("/api/v1/analyze")
def analyze_sms(req: SMSAnalyzeRequest) -> Dict[str, Any]:
    t0 = time.perf_counter()
    engine = get_analyzer()
    result = engine.analyze(body=req.body, sender=req.sender)
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    runtime_stats["total_analyzed"] += 1
    runtime_stats["status_counts"][result["status"]] += 1
    if result["status"] in ("SCAM", "SUSPICIOUS"):
        runtime_stats["scam_category_counts"][result["category_ar"]] += 1

    return {
        "sender": req.sender,
        "body": req.body,
        "latency_ms": latency_ms,
        **result,
    }


@app.post("/api/v1/analyze/batch")
def analyze_sms_batch(req: BatchSMSRequest) -> Dict[str, Any]:
    t0 = time.perf_counter()
    engine = get_analyzer()
    results = []
    for msg in req.messages:
        res = engine.analyze(body=msg.body, sender=msg.sender)
        runtime_stats["total_analyzed"] += 1
        runtime_stats["status_counts"][res["status"]] += 1
        if res["status"] in ("SCAM", "SUSPICIOUS"):
            runtime_stats["scam_category_counts"][res["category_ar"]] += 1
        results.append({"sender": msg.sender, "body": msg.body, **res})
    return {
        "count": len(results),
        "total_latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        "results": results,
    }


@app.post("/api/v1/feedback")
def submit_feedback(req: FeedbackRequest) -> Dict[str, Any]:
    FEEDBACK_LOG.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sender": req.sender,
        "body": req.body,
        "user_label": req.user_label,
        "notes": req.notes,
    }
    with open(FEEDBACK_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    runtime_stats["feedback_count"] += 1
    return {
        "saved": True,
        "message_ar": "شكراً لك! تم تسجيل بلاغك وسيُستخدم لتحسين دقة الحماية.",
        "total_feedback": runtime_stats["feedback_count"],
    }


@app.get("/api/v1/stats")
def get_dashboard_stats() -> Dict[str, Any]:
    metrics_path = ARTIFACTS_DIR / "metrics_report.json"
    metrics = {}
    if metrics_path.exists():
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)
    return {
        "runtime": {
            "total_analyzed": runtime_stats["total_analyzed"],
            "status_breakdown": dict(runtime_stats["status_counts"]),
            "top_scam_categories": dict(runtime_stats["scam_category_counts"]),
            "feedback_submitted": runtime_stats["feedback_count"],
            "started_at": runtime_stats["started_at"],
        },
        "model_evaluation": metrics,
    }
