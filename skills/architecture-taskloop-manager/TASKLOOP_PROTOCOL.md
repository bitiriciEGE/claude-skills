# Taskloop Protocol

## Purpose

A taskloop is a bounded execution cycle for progressing through a phase safely.

It is not an infinite autonomous loop.

It is not permission to keep changing files without review.

It is a controlled sequence of small, validated actions.

## When to start a taskloop

Start a taskloop only when:

- The goal is clear enough to act.
- The active phase is known.
- The next action is safe.
- Validation is possible.
- The loop has a maximum iteration count.
- The stop condition is explicit.

If these are not true, do not start a taskloop.

Write `Unknown / needs clarification` for missing requirements.

## Required taskloop header

Before starting, output:

```text
TASKLOOP START

Loop goal:
Active phase:
Max iterations:
Stop condition:
Validation method:
Files or areas in scope:
Files or areas out of scope:
Risk level:
Approval status:
```

## Default limits

Default max iterations: 5

Use fewer iterations when the task is risky.

Never exceed the max iteration count without user approval.

## Iteration format

For each iteration, use:

```text
TASKLOOP ITERATION <n>/<max>

Objective:
Action:
Result:
Validation:
Issues found:
Memory update:
Decision:
- Continue / Stop / Ask user / Change plan
```

## Stop conditions

Stop the taskloop when any of these occur:

- The phase completion criteria are met.
- Validation fails.
- A blocker appears.
- Required information is unknown.
- Risk increases.
- The max iteration count is reached.
- The user asks to stop.
- A code change requires approval.
- The task drifts from the original goal.

## After taskloop ends

Output:

```text
TASKLOOP END

Status:
Completed:
Not completed:
Validation result:
Blockers:
Recommended next action:
Memory updated:
Approval needed:
```

Then update:

`.claude/architecture-taskloop/TASKLOOP_STATE.md`

and append a short entry to:

`.claude/architecture-taskloop/SESSION_LOG.md`
