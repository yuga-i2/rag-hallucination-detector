import json
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator

from hd import config, db
from hd.verdict import decide


def load_model():
    """Use the method that won on validation; METHOD overrides it."""
    from hd.scorers import build_scorer
    art = config.artifacts_dir()
    path = art / "thresholds.json"
    if not path.exists():
        raise RuntimeError(f"{path} missing. Run: python -m hd.evaluate")
    settings = json.loads(path.read_text())
    name = os.getenv("METHOD") or settings["default"]
    scorer = build_scorer(name, art)
    if scorer.version != settings[name]["version"]:
        raise RuntimeError("Threshold was tuned for another model. Run hd.evaluate again.")
    return scorer, settings[name]["threshold"]


class CheckRequest(BaseModel):
    source: str = Field(min_length=1, max_length=50_000)
    answer: str = Field(min_length=1, max_length=10_000)

    @field_validator("source", "answer")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init()
    app.state.scorer, app.state.threshold = load_model()
    yield


app = FastAPI(title="RAG hallucination detector", lifespan=lifespan)


@app.get("/health")
def health(request: Request):
    return {"status": "ok", "model_version": request.app.state.scorer.version}


@app.post("/check")
def check(body: CheckRequest, request: Request):
    scorer, threshold = request.app.state.scorer, request.app.state.threshold
    t0 = time.perf_counter()
    try:
        support, cut = scorer.score(body.source, body.answer)
    except Exception:
        raise HTTPException(500, "Model failed to score this input")
    ms = 1000 * (time.perf_counter() - t0)
    verdict, confidence = decide(support, threshold)
    db.save_check(len(body.source), len(body.answer), verdict, support, confidence,
                  scorer.version, ms, cut)
    return {"verdict": verdict, "confidence": round(confidence, 3),
            "support_score": round(support, 3), "cut_off": cut,
            "model_version": scorer.version, "response_ms": round(ms, 1)}


@app.get("/stats")
def stats(limit: int = Query(20, ge=1, le=200)):
    return {"by_model": db.query("by_model"), "recent": db.query("recent", (limit,)),
            "leaderboard": db.query("leaderboard", ("f1", 0))}
