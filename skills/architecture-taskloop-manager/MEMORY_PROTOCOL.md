# Memory Protocol

## Purpose

The memory files preserve architecture, phase progress, blockers, validation state, and resume points across interruptions.

Memory must be factual, concise, and updateable.

Do not use memory files as a dumping ground.

Do not invent missing context.

Use `Unknown / needs clarification`.

## Workspace memory location

Use:

`.claude/architecture-taskloop/`

Files:

- `ARCHITECTURE_MEMORY.md`
- `TASKLOOP_STATE.md`
- `SESSION_LOG.md`

## ARCHITECTURE_MEMORY.md

This file stores durable project-level understanding.

Required sections:

```markdown
# Architecture Memory

## Project / Goal name
Unknown / needs clarification

## Last updated
Unknown / needs clarification

## Current high-level goal
Unknown / needs clarification

## Context summary
Unknown / needs clarification

## Constraints
Unknown / needs clarification

## Architecture overview
Unknown / needs clarification

## Key decisions
Unknown / needs clarification

## Phase plan
Unknown / needs clarification

## Active phase
Unknown / needs clarification

## Completed phases
Unknown / needs clarification

## Remaining phases
Unknown / needs clarification

## Known blockers
Unknown / needs clarification

## Validation strategy
Unknown / needs clarification

## Safety boundaries
Unknown / needs clarification

## Resume point
Unknown / needs clarification
```

## TASKLOOP_STATE.md

This file stores current execution state.

Required sections:

```markdown
# Taskloop State

## Status
Idle / Active / Paused / Blocked / Completed / Interrupted

## Last updated
Unknown / needs clarification

## Active goal
Unknown / needs clarification

## Active phase
Unknown / needs clarification

## Current taskloop
Unknown / needs clarification

## Current iteration
Unknown / needs clarification

## Max iterations
Unknown / needs clarification

## Last completed action
Unknown / needs clarification

## Next action
Unknown / needs clarification

## Stop condition
Unknown / needs clarification

## Validation status
Unknown / needs clarification

## Blockers
Unknown / needs clarification

## Files touched
Unknown / needs clarification

## Files planned
Unknown / needs clarification

## Approval required
Unknown / needs clarification

## Resume instructions
Unknown / needs clarification
```

## SESSION_LOG.md

Append-only chronological log.

Each entry format:

```markdown
## <timestamp>

Event:
Active phase:
Completed:
Remaining:
Blockers:
Validation:
Next action:
Notes:
```

## Update rules

Update memory:

- After activation
- After architecture planning
- After phase selection
- After taskloop start
- After each taskloop iteration
- After taskloop end
- After validation
- Before interruption
- After resuming
- Before code modification
- After code modification

## Safety rules

- Never erase useful prior memory without replacing it with a better structured version.
- Preserve historical decisions unless they are explicitly superseded.
- Mark superseded decisions clearly.
- Do not claim validation passed unless it was actually performed.
- If the memory contradicts the current project state, flag it as a blocker.
