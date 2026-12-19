"""Optional offline HTTP interface for rule-based evaluation."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from src.evaluator import LLMEvaluator

app = FastAPI(title="AI Output Evaluator", version="0.1.0")


class EvaluationRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    id: str = Field(max_length=200)
    prompt: str = Field(max_length=20000)
    model_output: str = Field(max_length=20000)
    expected_keywords: list[str] = Field(max_length=100)
    min_length: int = Field(ge=0, le=20000)
    keyword_threshold: float = Field(default=0.8, ge=0, le=1)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/evaluate")
def evaluate(request: EvaluationRequest):
    case = request.model_dump(exclude={"keyword_threshold"})
    try:
        evaluator = LLMEvaluator.from_cases([case], request.keyword_threshold)
        result = evaluator.evaluate_case(case)
    except (ValueError, TypeError):
        raise HTTPException(status_code=422, detail="Invalid evaluation case.") from None
    return {"semantic_accuracy_assessed": False, "result": result}
