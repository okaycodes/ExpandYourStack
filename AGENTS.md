# Project guidance

## Project context

- Build the hackathon solution described in [README.md](README.md), following the scope and acceptance walkthrough in [BUILD_PLAN.md](BUILD_PLAN.md).
- The core stack is Python 3.12, FastAPI, Jinja, HTMX, CSS, and OpenAI. Keep the core product in that stack; treat the Kotlin Android client as deferred.
- Read the relevant project docs, domain glossary, and ADRs before changing behavior. Use the vocabulary and decisions they establish.

## Feature workflow

For every feature, use the installed Matt Pocock skills in this order:

1. **`grill-with-docs`** — explore the relevant docs and code, then interview the user until the design is agreed. Capture durable domain decisions in the project docs as the skill directs.
2. **`to-spec`** — turn the agreed design into a spec. Identify the highest useful public test seam and confirm proposed seams with the user before writing tests. Publish through the configured tracker; if tracker setup is missing, resolve that setup before proceeding.
3. **`to-tickets`** — propose demoable vertical slices with genuine blocking edges. Get the user's agreement on granularity and dependencies before publishing tickets through the configured tracker.
4. **`implement` with `tdd`** — implement an approved ticket one behavior at a time. Follow red → green: write one failing behavior test, add the smallest implementation that passes, then repeat. Keep tests at agreed public seams and avoid implementation-coupled assertions.
5. **`code-review`** — review the completed change against both the agreed spec and project standards; address findings before calling the feature done.

Do not skip ahead when a skill requires user agreement. Explain proposed test seams and ticket blockers plainly so the user can make those decisions.

## Working with the project owner

- The project uses Python for a hackathon. Explain relevant Python concepts and the purpose of commands as the work progresses.
- When guiding the owner through terminal work, give one command at a time and wait for its output before choosing the next command.
- Keep the owner involved in product and design decisions; use the workflow skills to structure those discussions.

## Decision and commit records

- Record meaningful product and engineering decisions in [`.worklog/README.md`](.worklog/README.md) using the next available decision ID.
- For commits that implement a logged decision, add its `Decision: Dn` trailer as described in the worklog. Preserve existing Git history.
