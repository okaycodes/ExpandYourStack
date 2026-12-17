# Project guidance

## Project context

- Build the hackathon solution described in [HACKATHON_INSTRUCTIONS.md](HACKATHON_INSTRUCTIONS.md), following the scope and acceptance walkthrough in [BUILD_PLAN.md](BUILD_PLAN.md).
- The core stack is Python 3.12, FastAPI, Jinja, HTMX, CSS, and OpenAI. Keep the core product in this stack; treat the Kotlin Android client as deferred.
- Treat [ARCHITECTURE.md](ARCHITECTURE.md) as the source of truth for the system architecture, module boundaries, and technical constraints.
- Read relevant project documentation, the domain glossary, and ADRs before changing behavior. Use the vocabulary and decisions they establish.
- Keep all five hackathon capabilities in scope: skill profile, gap analysis, learning path, progress check, and agent feature.
- Prioritise a working, demonstrable implementation over speculative extensions.
- The agent feature must have a deterministic fallback when an LLM call fails.
- Do not introduce new dependencies, frameworks, or architectural patterns without explaining the trade-offs and obtaining the project owner's agreement.

## Project documentation

Use each authoritative reference for the decisions it governs.

| Reference                                 | Authority                                                                  |
| ----------------------------------------- | -------------------------------------------------------------------------- |
| [README.md](README.md)                    | Project overview, stack, and local setup                                    |
| [Hackathon instructions](HACKATHON_INSTRUCTIONS.md) | Original challenge requirements and submission rules              |
| [BUILD_PLAN.md](BUILD_PLAN.md)            | Product scope, delivery phases, priorities, and acceptance walkthrough     |
| [ARCHITECTURE.md](ARCHITECTURE.md)        | System structure, feature boundaries, and technical constraints            |
| [GLOSSARY.md](GLOSSARY.md)                | Domain terminology and definitions                                         |
| [Design guide](app/docs/design/README.md) | Visual design, interaction conventions, and approved exceptions to mockups |
| [Feature specifications](.scratch/)       | Agreed feature behaviour and detailed acceptance criteria                  |
| Architectural decision records (ADRs)     | Architectural choices and their rationale                                  |
| [Work log](.worklog/README.md)            | Engineering decisions, decision IDs, and Git traceability                  |

Before proposing or implementing UI changes, read the [design guide](app/docs/design/README.md) and the relevant visual references. Apply its approved exceptions and flag any unresolved conflicts with domain rules or accepted requirements before implementation.

Before planning or implementing a feature:

1. Read `ARCHITECTURE.md` and identify the relevant architectural constraints.
2. Read the relevant sections of `BUILD_PLAN.md`.
3. Review applicable feature specifications, domain documentation, and ADRs.
4. Inspect existing implementations and reuse established patterns where appropriate.

If implementation requirements conflict with documented architecture:

- Do not silently introduce an architectural change.
- Explain the conflict and its implications.
- Present reasonable alternatives and discuss them with the project owner.
- Proceed only after the owner agrees to the proposed direction.
- Update `ARCHITECTURE.md` and record the decision when the agreed change materially affects the architecture.

## Starting or resuming a session

At the beginning of every new Codex conversation:

1. Read this file.
2. Read [README.md](README.md), [HACKATHON_INSTRUCTIONS.md](HACKATHON_INSTRUCTIONS.md), and [BUILD_PLAN.md](BUILD_PLAN.md).
3. Read [ARCHITECTURE.md](ARCHITECTURE.md) to understand the current system design.
4. Read [.worklog/README.md](.worklog/README.md) to understand existing decisions and their IDs.
5. Inspect the current Git state using `git status` and relevant recent commits.
6. Read the relevant feature specifications, ADRs, domain documentation, and existing implementation before proposing changes.

Do not assume that previous conversation context is available in a new session.

- Treat the repository and its documentation as the source of truth, not previous chat summaries.
- Identify incomplete work, uncommitted changes, and existing implementation before proceeding.
- Never overwrite or discard existing user changes without permission.
- If previous implementation decisions are unclear, investigate the repository and ask the project owner rather than guessing.
- Avoid creating a new conversation for every minor task. Use separate conversations for substantial, independent features or when the existing context is no longer useful.

## Feature workflow

For every feature, we use the installed Matt Pocock skills in this order:

1. **`grill-with-docs`** — we explore relevant documentation and code, then interview the user until the design is agreed. Capture durable domain decisions in project documentation as the skill directs.
2. **`to-spec`** — we turn the agreed design into a specification. Identify the highest useful public test seam and confirm proposed seams with the user before writing tests. Ensure the specification is consistent with `ARCHITECTURE.md`. Publish through the configured tracker; if tracker setup is missing, resolve that setup before proceeding.
3. **Architecture checkpoint** — we identify affected features, shared components, dependencies, and architectural implications. Confirm that the proposed design fits the existing architecture. If a structural change is needed, discuss and agree on it with the project owner before proceeding. Update the architecture documentation when necessary.
4. **`to-tickets`** — you propose demoable vertical slices with genuine blocking edges. Include relevant architectural constraints in the tickets. Get the user's agreement on granularity and dependencies before publishing tickets through the configured tracker.
5. **`implement` with `tdd`** — implement an approved ticket one behavior at a time. Follow red → green: write one failing behavior test, add the smallest implementation that passes, then repeat. Keep tests at agreed public seams and avoid implementation-coupled assertions.
6. **`code-review`** — review the completed change against the agreed specification, project standards, and `ARCHITECTURE.md`. Address findings before calling the feature done.

Do not skip ahead when a skill requires user agreement. Explain proposed test seams and ticket blockers plainly so the user can make those decisions.

Do not invent completed specifications, approvals, tickets, test results, or reviews.

## Architecture guidelines

- Follow the feature-first modular architecture documented in `ARCHITECTURE.md`.
- Keep feature-specific responsibilities and implementation details within their owning feature.
- Use shared infrastructure only for genuinely shared concerns.
- Avoid circular dependencies and direct access to another feature's private implementation details.
- Keep cross-feature interactions behind agreed service interfaces.
- Do not move responsibilities between features or introduce new architectural layers without discussing the change with the owner.
- Prefer the simplest implementation that respects the established architecture.
- Keep the architecture document concise and focused on durable structural decisions, not temporary implementation details.

### Architecture review

Before considering an implementation complete, verify:

- Does the implementation follow `ARCHITECTURE.md`?
- Are responsibilities kept within the appropriate feature?
- Are cross-feature dependencies handled through agreed interfaces?
- Is shared functionality placed in the appropriate shared module?
- Have existing architectural patterns been reused?
- Does the implementation introduce an undocumented architectural decision?

Report architectural violations and proposed changes separately. Do not silently change the architecture to accommodate an implementation.

## Working with the project owner

- The project uses Python for a hackathon. Explain relevant Python concepts and the purpose of commands as the work progresses.
- When guiding the owner through terminal work, give one command at a time and wait for its output before choosing the next command.
- Keep the owner involved in product and design decisions.
- Use the workflow skills to structure discussions, but avoid unnecessary ceremony for trivial changes.
- Distinguish between recommendations, decisions made by the owner, and implementation performed by the agent.
- Do not claim that a command, test, integration, or deployment succeeded without verifying its output.

## Decision and commit records

- Record meaningful product and engineering decisions in [.worklog/README.md](.worklog/README.md) using the next available sequential decision ID.
- Log decisions when they are made, not retrospectively at the end of development.
- Add the decision entry in the same commit as the first code implementing the decision, or in an earlier commit.
- For commits that implement a logged decision, add its `Decision: Dn` trailer as described in the work log.
- A commit implementing multiple decisions must include one trailer per decision.
- Do not invent decision IDs or reuse existing ones.
- If a new implementation requires changing an existing decision, discuss the change with the owner and document the rationale.
- Update `ARCHITECTURE.md` when an agreed decision materially changes system structure, feature boundaries, shared infrastructure, or technical constraints.
- Do not update architecture documentation for routine implementation details that do not change the system design.
- Preserve existing Git history. Never squash, rebase, or force-push.
- Do not create commits unless requested or explicitly agreed with the owner.

## Session continuity and agent logs

- Codex conversations are separate sessions. Do not assume that context automatically carries between them.
- Use project documentation, Git history, and existing specifications to recover context when starting a new session.
- Use `/compact` when continuing a task whose previous context remains relevant.
- Start a new conversation when moving to a substantially independent task.
- Do not treat `/compact` as a substitute for preserving original session transcripts.
- Do not delete, overwrite, or intentionally discard original Codex session logs.
- Preserve the original session transcripts required for hackathon submission.
- When preparing logs for submission, create sanitised copies rather than modifying the original transcripts.
- Remove personal file paths, email addresses, account IDs, API keys, access tokens, and other secrets from submitted logs.
- Never include `.env` contents, credentials, or secrets in source code, documentation, logs, or stored application data.

## Testing and verification

- Follow the agreed TDD workflow for feature implementation.
- Run the relevant tests after each meaningful implementation change.
- Add regression tests when fixing bugs.
- Test both successful and unsuccessful LLM interactions, including API failures and unavailable credentials.
- Verify the five required capabilities through the actual application interface.
- Distinguish between automated test coverage and functionality demonstrated manually.
- Report failing tests and known limitations honestly.

## Hackathon delivery

- Keep the README accurate and ensure another developer can run the project locally.
- Aim to keep the decision log within the organisers' 200-line limit.
- Ensure decision IDs can be traced to their implementation commits.
- Preserve the original Git history.
- Keep agent configuration and relevant session logs available for submission.
- Ensure the final demo demonstrates all five required capabilities.
- Prioritise completion of mandatory capabilities before optional extensions.
