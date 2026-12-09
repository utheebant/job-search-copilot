# Job Search Copilot

An owner-operated agentic job search assistant. It evaluates a role against a resume, researches company context supplied by the user, prepares application material, and checks the draft against the source resume before returning it for human review.

This is a standalone service. An owner-page UI and authenticated proxy have been added to the local Resume Companion checkout, but those integration changes have not yet been pushed to its GitHub repository.

## First milestone

- Paste resume text and a job description into a private workflow.
- Run specialist LangGraph nodes for role analysis, evidence-based fit assessment, application drafting, and quality review.
- Return structured results and revision notes; the user makes the final decision.
- Do not send applications, email recruiters, or persist resumes or job descriptions.
- Require an owner bearer token on API requests.

Company research is initially grounded in context the owner provides. A live web research tool is a later milestone so its data sources and costs can be chosen deliberately.

## Local setup

1. Create and activate a Python 3.12 virtual environment.
2. Install the project: `pip install -e .`
3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY` and a long random `OWNER_API_TOKEN`.
4. Start the API on port 8001: `uvicorn job_search_copilot.main:app --reload --app-dir src --port 8001`
5. In Resume Companion's local environment, set `JOB_SEARCH_COPILOT_URL=http://127.0.0.1:8001` and `JOB_SEARCH_COPILOT_TOKEN` to the same secret.
6. Open Resume Companion's `/admin` page and select **Job Search Copilot**.

The service binds to localhost for local development. Keep `.env` private. The LLM provider receives the submitted resume and job description for processing; do not submit another person's data without authorization.

## Compose deployment with Resume Companion

Keep `job-search-copilot` and `resume-companion-deploy` as sibling directories on the host. In Resume Companion's `.env.production`, set `JOB_SEARCH_COPILOT_URL=http://job-search-copilot:8001` and `JOB_SEARCH_COPILOT_TOKEN` to a unique random service token. Build the standalone service image from its project directory:

```bash
sudo docker build -t job-search-copilot:latest .
```

Then, from `resume-companion-deploy`, start the profile:

```bash
sudo docker compose --profile job-search --env-file .env.production up -d --build
```

The Copilot container has no published host port; only Resume Companion can reach it over the Compose network. The token is sent only from the Resume Companion server to the Copilot server.

## API

- `GET /health` — liveness check.
- `POST /api/v1/analyze` — run the workflow. Send `Authorization: Bearer <OWNER_API_TOKEN>`.

The owner token is for a trusted server-to-server call. Do not put it in browser JavaScript; when connecting the owner page, have Resume Companion authenticate the owner and proxy requests to this API.

## Roadmap

1. **Foundation in place:** owner-only graph workflow and structured output. The Resume Companion owner-page integration is ready in the local checkout and pending its own commit and push.
2. Add a web research tool with source links and bounded usage.
3. Add evaluation and observability for quality, latency, and token cost.
4. Add a review-and-revise checkpoint before drafts are finalized.
5. Deploy the service with secrets and private networking; add persistent storage only if saved application history is needed.

## Architecture

See [docs/architecture.md](docs/architecture.md). The planned target for the owner-page screen and authenticated backend proxy is the [Resume Companion repository](https://github.com/utheebant/resume-companion).
