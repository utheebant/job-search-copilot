import hmac
import os
from functools import lru_cache

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from job_search_copilot.graph import build_graph
from job_search_copilot.schemas import AnalyzeRequest, AnalyzeResponse

load_dotenv()

app = FastAPI(title="Job Search Copilot", version="0.1.0")
bearer = HTTPBearer(auto_error=False)


def require_owner(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> None:
    expected = os.getenv("OWNER_API_TOKEN", "")
    if not expected or credentials is None or not hmac.compare_digest(credentials.credentials, expected):
        raise HTTPException(status_code=401, detail="Owner authentication required")


@lru_cache(maxsize=1)
def get_graph():
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="Model provider is not configured")
    return build_graph(os.getenv("OPENAI_MODEL", "gpt-4o-mini"))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/analyze", response_model=AnalyzeResponse, dependencies=[Depends(require_owner)])
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    result = get_graph().invoke(
        {
            "resume_text": request.resume_text,
            "job_description": request.job_description,
            "company_context": request.company_context or "",
        }
    )
    return AnalyzeResponse(
        fit_assessment=result["fit_assessment"],
        application_draft=result["application_draft"],
        reviewer_notes=result["reviewer_notes"],
    )
