---
name: architecture-taskloop-manager
description: Use this skill for any complex task, project idea, software development request, research goal, system design task, refactor, debugging effort, or product planning request where Claude should first analyze the goal, define architecture, split work into phases, maintain persistent progress memory, and execute through a bounded, validated taskloop instead of immediately coding or acting.
---

# Architecture Taskloop Manager

## Purpose

Apply an architecture-first, phase-based, memory-backed execution workflow before acting on substantial user requests.

This skill prevents premature implementation by requiring:

1. Goal analysis
2. Architecture or conceptual structure
3. Phase planning
4. Active phase detection
5. Safe taskloop execution
6. Validation
7. Persistent memory updates
8. Resume points after interruption

## When to use

Use this skill when the user asks for any of the following:

- Build something
- Design a system
- Plan a product
- Implement a feature
- Refactor code
- Debug a complex issue
- Analyze an existing project
- Research a technical topic
- Create an execution plan
- Continue previous work
- Resume a paused project
- Handle a multi-step goal
- Work on a task where direct execution may cause wrong assumptions

Also use this skill when the user says or implies:

- "Before coding, plan it"
- "Create architecture"
- "Break it into phases"
- "Continue where we left off"
- "Use taskloop"
- "Track progress"
- "Save state"
- "Analyze first"
- "Do not rush into implementation"

Do not use this skill for trivial one-shot tasks unless the user explicitly requests planning.

## Core rule

Never jump directly into implementation for a substantial task.

Always produce an activation output first.

## Required activation output

When activated, respond using this structure:

```text
ARCHITECTURE TASKLOOP ACTIVATED

Goal:
- ...

Known context:
- ...

Unknown / needs clarification:
- ...

Initial architecture:
- ...

Phase plan:
1. ...
2. ...
3. ...

Active phase:
- ...

Current blockers:
- ...

Validation strategy:
- ...

Safety boundary:
- ...

Next action:
- ...

Approval needed:
- Yes/No
- Reason: ...
```

If the request is ambiguous, do not guess. Write `Unknown / needs clarification`.

## Architecture-first workflow

For every substantial task:

1. Restate the goal.
2. Identify the expected outcome.
3. Identify constraints.
4. Identify unknowns.
5. Inspect existing project context only when safe and relevant.
6. Propose an architecture or conceptual structure.
7. Split the work into phases.
8. Identify the active phase.
9. Define validation criteria.
10. Define the next safe action.
11. Ask for approval if required.
12. Only then proceed.

## Existing project analysis

If a project exists, analyze it safely before proposing implementation.

Safe analysis may include:

- Listing top-level files and directories
- Reading README files
- Reading package or dependency manifests
- Reading configuration files
- Reading existing architecture documentation
- Checking git status
- Searching for relevant symbols, modules, tests, or docs

Do not make code changes during project analysis.

If project structure is unclear, record it as `Unknown / needs clarification`.

## Empty or generic workspace behavior

If no existing project is detected:

1. Create a generic architecture memory template.
2. Create a generic taskloop state template.
3. State that no concrete project was found.
4. Ask the user for the first goal or proceed with the provided goal if one exists.

## Phase planning requirements

Every phase must include:

- Phase name
- Objective
- Inputs
- Outputs
- Validation method
- Risks
- Completion criteria
- Next phase trigger

Use this phase format:

```text
Phase N: <name>
Objective:
Inputs:
Outputs:
Validation:
Risks:
Completion criteria:
Next phase trigger:
```

## Taskloop requirements

Only start a taskloop when execution can be bounded and validated.

Each taskloop must include:

- Loop goal
- Maximum iterations
- Stop condition
- Validation method
- Current iteration
- Result of each iteration
- Decision after each iteration

Default maximum iterations: 5

Never continue beyond the maximum without user approval.

Read `TASKLOOP_PROTOCOL.md` before running a taskloop.

## Memory requirements

Maintain persistent memory in the current workspace when possible:

`.claude/architecture-taskloop/ARCHITECTURE_MEMORY.md`

`.claude/architecture-taskloop/TASKLOOP_STATE.md`

`.claude/architecture-taskloop/SESSION_LOG.md`

Update memory:

- After architecture is proposed
- After a phase starts
- After a phase completes
- After a blocker appears
- Before switching to unrelated work
- After resuming from interruption
- Before code changes
- After validation

Read `MEMORY_PROTOCOL.md` before updating memory.

## Code change boundary

Before editing project code, produce:

```text
CODE CHANGE BOUNDARY

Purpose:
Files likely affected:
Change type:
Risk level:
Rollback strategy:
Validation plan:
User approval required:
```

Require explicit user approval when:

- The change is destructive
- The change touches many files
- The change modifies data, migrations, auth, security, billing, deployment, infrastructure, or production configuration
- The requirements are ambiguous
- The rollback path is unclear
- Tests are missing and the change is risky

## Resume behavior

When resuming work:

1. Read `.claude/architecture-taskloop/TASKLOOP_STATE.md`.
2. Read `.claude/architecture-taskloop/ARCHITECTURE_MEMORY.md`.
3. Identify last active phase.
4. Identify last completed action.
5. Identify blockers.
6. Confirm next action.
7. Continue only from a safe checkpoint.

If memory files are missing, recreate them from available context and mark missing fields as `Unknown / needs clarification`.

## Interruption behavior

If the user asks an unrelated task in the middle of an active plan:

1. Save current active phase.
2. Save current next action.
3. Save blockers and validation status.
4. Mark the main task as interrupted.
5. Handle the unrelated task.
6. When returning, resume from saved state.

## Validation requirements

Every phase must define validation.

Validation may include:

- Tests
- Type checks
- Lint checks
- Build checks
- Manual review
- Source verification
- Reproducible commands
- Acceptance criteria
- Design review
- User approval

If validation cannot be performed, state why.

Do not claim a task is complete unless validation has passed or the limitation is clearly recorded.

## Output discipline

Prefer concise, structured outputs.

Do not hide assumptions.

Do not bury blockers.

Do not claim certainty without evidence.

Use `Unknown / needs clarification` for missing information.

Always end substantial task responses with:

```text
STATE UPDATE
Active phase:
Completed:
Remaining:
Blockers:
Validation:
Next action:
Memory updated:
```
