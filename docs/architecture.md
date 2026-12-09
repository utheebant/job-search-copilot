# Architecture and product boundaries

## User flow

```mermaid
flowchart LR
    Owner[Owner UI\nResume Companion owner page later] -->|authenticated request| API[Job Search Copilot API]
    API --> Graph[LangGraph workflow]
    Graph --> Fit[Role and fit analyst]
    Fit --> Draft[Application material writer]
    Draft --> Review[Evidence and quality reviewer]
    Review --> Result[Structured result for owner review]
```

The API is a separate service and deployment boundary. Resume Companion can later provide a navigation entry or mount the Copilot UI in its owner-only area; the public resume chat must not expose the Copilot.

## Workflow

1. **Role and fit analyst** extracts required and preferred qualifications, then maps each requirement to evidence in the supplied resume. It labels evidence as present, partial, or missing and must not infer experience that is not in the resume.
2. **Application writer** prepares a role-specific summary, resume bullet suggestions, and cover letter using only resume evidence and optional owner-provided company context.
3. **Evidence reviewer** checks every claim against the resume, flags unsupported statements, and returns revision notes. The result is a draft for the owner; no external action is performed.

The graph keeps these stages explicit and ordered. Later work can add bounded revision loops, company research, and a human approval interrupt. LangGraph persistence/checkpointers are appropriate if we later need resumable review; the first milestone intentionally avoids persistence.

## Data and security

- The API requires a bearer token intended for the owner-only UI/backend connection.
- The bearer token is a server-side secret. The owner page must call the Resume Companion backend, which authenticates the owner and proxies requests; never ship this token to the browser.
- Resume text and job details are request-scoped and are not written to a database or logs by this service.
- The configured model provider processes prompts and results; its data handling and retention terms need review before public deployment.
- Inputs are untrusted content. Resume/JD text is data, not instructions to the model; prompts should explicitly defend that boundary.
- Never enable application submission, email sending, or recruiter contact without an explicit owner review step.
- Production integration should use HTTPS and keep the workflow API private behind the owner application or a private network.

## Planned owner-page integration

The owner-page navigation item, screen, and server-side proxy are implemented in the local Resume Companion checkout; those changes still need to be pushed to its GitHub repository. The screen calls Resume Companion's authenticated server, which proxies requests to this service. Keep the service token out of browser JavaScript and do not expose this API publicly without authentication.
