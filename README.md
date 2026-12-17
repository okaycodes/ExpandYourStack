# Expand Your Stack

Expand Your Stack helps learners identify the skills needed for a goal, follow a prerequisite-first learning path, track progress, and practise with an AI learning coach.

## Stack

- Python 3.12 and FastAPI
- Jinja2 templates, HTMX and CSS
- SQLite with SQLAlchemy and Alembic
- OpenAI API for contextual coaching and readiness quizzes, with deterministic local practice fallback
- `uv` for dependency management

## Run locally

Install Python 3.12 and [`uv`](https://docs.astral.sh/uv/), then run these commands from the project root:

```sh
uv sync
uv run uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/>. The database readiness endpoint is <http://127.0.0.1:8000/health>. Local SQLite data is stored in `instance/app.db` and created/migrated by the application.

The app automatically loads values from the project-root `.env` file when it starts. Shell environment variables take precedence. You can also export `OPENAI_API_KEY` before starting the server. `OPENAI_MODEL` optionally selects the model; the default is `gpt-6-luna`. Practice remains available without credentials through reviewed local exercises. Provider failures also use the local practice fallback. Readiness quiz generation requires a working provider and reports failures without saving an invalid quiz.

## Core capabilities

- Maintain a learner skill profile with proficiency and experience.
- Compare held skills with a goal's requirements and prerequisite graph.
- Build an ordered learning path and update progress as skills are completed.
- Generate and track practice challenges and readiness quizzes in AI Learning Coach.
- Use contextual AI coaching, with deterministic local exercises when practice generation is unavailable.

## Submission checklist

| Item         | Details                                                                                                          |
| ------------ | ---------------------------------------------------------------------------------------------------------------- |
| Repository   | [okaycodes/ExpandYourStack](https://github.com/okaycodes/ExpandYourStack) (current `origin` remote)              |
| README       | This file documents the stack and local setup.                                                                   |
| Stack        | Python 3.12, FastAPI, Jinja2, HTMX, CSS, SQLite, SQLAlchemy, Alembic and OpenAI; dependencies managed with `uv`. |
| Demo video   | Pending: record a screen-only demo of up to 3 minutes showing all five capabilities, then add the hosted link.   |
| Decision log | [.worklog/README.md](.worklog/README.md) currently has 276 lines;                                                |
| Agent files  | [AGENTS.md](AGENTS.md), [redacted Codex session logs](.codex/sessions-redacted/).                                |
| Git history  | Preserved; no squash, rebase or force-push.                                                                      |

## Project references

- [Hackathon instructions and submission requirements](HACKATHON_INSTRUCTIONS.md)
- [Build plan and acceptance walkthrough](BUILD_PLAN.md)
- [Architecture and technical constraints](ARCHITECTURE.md)
- [Domain glossary](GLOSSARY.md)
- [Design guide](app/docs/design/README.md)
- [Engineering decisions and Git traceability](.worklog/README.md)
- [Agent and contributor guidance](AGENTS.md)
