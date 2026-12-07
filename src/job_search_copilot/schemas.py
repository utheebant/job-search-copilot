from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(min_length=100, max_length=40_000)
    job_description: str = Field(min_length=100, max_length=30_000)
    company_context: str | None = Field(default=None, max_length=12_000)


class RequirementMatch(BaseModel):
    requirement: str
    priority: str
    evidence: str
    status: str


class FitAssessment(BaseModel):
    role_summary: str
    requirements: list[RequirementMatch]
    strengths: list[str]
    gaps: list[str]
    fit_summary: str


class ApplicationDraft(BaseModel):
    resume_summary: str
    suggested_bullets: list[str]
    cover_letter: str


class AnalyzeResponse(BaseModel):
    fit_assessment: FitAssessment
    application_draft: ApplicationDraft
    reviewer_notes: list[str]
    human_review_required: bool = True
