# Go beyond your stack

**Build learning paths in an unfamiliar stack**

This repo contains the info to get you started with this challenge and submit your solution.

Questions go to the [#hackathon-2026](https://proxify.slack.com/archives/C0CM2646JDD) channel in the network Slack.

## Run the application locally

The project uses Python 3.12 and [uv](https://docs.astral.sh/uv/). From the repository root, install the locked dependencies and start the development server:

```sh
uv sync
uv run uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/> for the dashboard. The database readiness endpoint is <http://127.0.0.1:8000/health>.

## Your distance and stacks

Your distance (close, medium, or far) and available stacks are on your dashboard in the Proxify Hackathons app. Pick one stack for your solution and start building with it.

## In this repo

- **`README.md`**: the one you and your agents are reading now.
- **`skills.json`:** the skill graph, a simplified version of Proxify's skill taxonomy.
- **`.worklog/README.md`:** the work log template.
- **`STACK_TIERS.md`:** the stack tiers table, showing the stacks in each distance for every home stack.

Clone this repo, then copy these files into your own new repository and build there. You can't push to this one. Your first commit in your own repository comes after kick-off.

## What you need

You need git and a coding agent signed in with your own account.

**Never keep a secret.** No keys, tokens or `.env` values in your repo, your logs or the data your service stores.

## The five core capabilities of your solution

All five core capabilities must be shown working on screen in your demo.

| Capability     | It must                                                                                                         |
| -------------- | --------------------------------------------------------------------------------------------------------------- |
| Skill profile  | Store skills, levels, experience and goal (a role, a project or a new stack) of users.                          |
| Gap analysis   | List the skills missing for the goal, starting from the skill graph. Additional skills can be added or removed. |
| Learning path  | Show the path to achieve the missing skills.                                                                    |
| Progress check | Tell when a step is done, what comes next, and what happens if the path changes.                                |
| Agent feature  | Show how the use of LLM/agent changes the experience.                                                           |

Judges score every entry the same way. Your video must show the five core capabilities working. Then we score how idiomatic your code is in the stack you built in, and how well your agent feature works, including when an LLM call fails.

## Extensions

Done with the five core capabilities? Go further with features of your own, and show each one in your video. Extensions don't add points, but if two shortlisted entries are tied, the one with more extensions wins.

## Interface and running it

- Any interface works: API, command line or UI.
- Your README explains how to run it locally.

## Submission checklist

| Item         | What we need                                                                                                                                     |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Repository   | A link to your code in your own public repository.                                                                                               |
| README       | Names the stack you built in and explains how to run the service locally.                                                                        |
| Stack        | The stack you built in, entered in the submission form.                                                                                          |
| Demo video   | Up to 3 minutes, screen recording only. All five core capabilities running on screen. Host it anywhere (YouTube, Vimeo, Loom) and send the link. |
| Decision log | Your main decisions and why you made them. Use the template, keep it under 200 lines, and be kind to the humans that will read it.               |
| Agent files  | Your agent configuration as it lives in your repo (for example AGENTS.md, hooks, plugins,                                                        |
|              | a `.claude` folder), plus any session logs your tool keeps.                                                                                      |
|              | There's no set format. Remove paths, emails and account IDs from your logs before you submit.                                                    |
| Git history  | Keep it as it is: don't squash, rebase or force-push.                                                                                            |

If your tool keeps no session logs, you can still submit your solution. The downside is that your agentic engineering practice will not be reviewed.

## Where to submit

Submit using the challenge page in the Proxify Hackathons app, **before Wed 9 Dec, 09:00 CET**. Results come on Mon 14 Dec, 12:00 CET.

## Rules reminder

- Solo.
- No client code or client data in your repo, your video or your examples.
- Your first commit comes after kick-off. Public templates, generators, libraries, plugins, and skills are fine; your own earlier code isn't, unless it's a public plugin or skill you wrote that other people already use.
- Build in one of the stacks that was assigned based on your distance tier. Solutions built in a different stack are discarded.
- Deadline: Wed 9 Dec, 09:00 CET.

## Practice challenges

Dashboard shows a compact next-step card linking to AI Learning Coach. Coach offers explicit practice creation for the current Active step and an accessible regeneration icon below the saved exercise. The OpenAI Responses API receives held skill names, proficiency and experience, the current goal and active skill. Exercises and ordered tasks are saved locally and survive restart; Regenerate and Retry AI create new records while retaining earlier ones. Earlier exercises can be revisited through Coach history, including completed and excluded steps. Opening a page does not generate practice.

Set `OPENAI_API_KEY` in the environment before starting the server to enable contextual AI practice. Optional `OPENAI_MODEL` selects the model (default `gpt-6-luna`). Without credentials, generation immediately uses reviewed local practice. Timeouts, API/network errors, refusal and invalid output also use local content with a concise reason and Retry AI action. The local catalog covers all 100 supplied skills, including design, project management and productivity tools. Exercises involving online services include offline design or sample-data work that needs no service account.

The overall provider attempt is limited to 60 seconds with SDK retries disabled. Forms provide pending feedback and a delayed message after ten seconds. Results remain attached to the originating saved step when context changes during generation, and are discarded if its goal was deleted. Storage failures show a recoverable error and preserve earlier exercises.

Coach task checkboxes are saved independently for each challenge, including older exercises and completed or excluded steps. With HTMX, changing a checkbox saves it; the Save button also supports normal form submission. Saved checks survive restart. Existing tasks and newly generated challenges start unchecked, while regeneration preserves earlier checks. Checking tasks does not automatically complete a skill or undo held skills. A fully checked challenge for the current Active step offers Mark skill complete; submission rechecks eligibility and stays in Coach with refreshed progress and the next step's saved exercise or Create action, without another provider call. Path and graph completion remain available independently.

Automated HTTP/HTMX tests use fake providers and isolated SQLite without live OpenAI calls. Actual timing, disabled/retry controls, responsive layout and navigation require owner manual verification; these tests do not establish a live AI demonstration.
