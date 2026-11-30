# AI 任务单

## Goal
One sentence. What must be true when the agent is done.

## Context
- Repo / folder:
- What you already know (evidence, with timestamps in UTC):
- What is NOT known yet:

## Hard rules
- Read only until the problem is reproduced. Show the reproduction.
- Every change goes through a branch and a PR. Do not merge. Do not deploy.
- Do not print secret values. Names only, or the last 4 characters.
- Do not touch: (list files, folders, other PRs)
- If something is uncertain or missing, stop and report. Do not guess numbers.

## Steps (with stop conditions)
1. Reproduce: ... If it does not reproduce, STOP and report what you saw.
2. Find the root cause: point at the exact line / row / log entry.
3. Smallest change + a test that fails before the fix and passes after.
4. Run the full test suite. If anything fails, STOP.
5. Open the PR using templates/pr_body.md.

## Report fields
- Evidence:
- Root cause:
- Change:
- How to verify:
- How to roll back:
- Still needs a person:
- Status: fixed | needs-human | cannot-fix
