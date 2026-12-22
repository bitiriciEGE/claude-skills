---
name: software-architecture
description: "Design, evaluate, and document software architecture before writing code. Use whenever starting a new software project, planning a major feature or system redesign, choosing an architecture style (modular monolith, microservices, serverless, event-driven), designing folder structure, module boundaries, data models, API contracts, or Architecture Decision Records (ADRs), or auditing an existing codebase's structure—even if the user simply asks \"how should I build or structure this project?\""
---

# Software Architecture

Design systems intentionally before writing application code. Every architectural decision trades off complexity, speed, cost, and future flexibility—make those trade-offs explicit and right-sized for the project.

## Core Principles

1. **Design before code**: Never scaffold directories or write implementation code until scope, architecture style, module boundaries, and the data model are agreed upon.
2. **Right-size by default (no over-engineering)**: Default to a **Modular Monolith** (single deployable unit with strict internal module boundaries) unless concrete scale, independent deployment, team autonomy, or fault-isolation needs justify distributed services.
3. **Plain-language trade-offs**: Explain *why* a pattern helps or hurts for *this* project. Avoid unexplained jargon; when introducing a term (e.g., "idempotency", "BFF", "strangler fig"), define its practical consequence in one sentence.
4. **Data and boundaries first**: Lock down core entities, state ownership (who can mutate what), and dependency direction before debating minor libraries or UI styling.
5. **Cross-agent compatibility**: This workflow works identically in Claude, ChatGPT/Codex, and Gemini/Antigravity. If the project has a context file such as `KONTEKST.md`, read it first and offer to record accepted ADRs there or under `docs/architecture/` upon user approval.

---

## Greenfield / Major Feature Workflow (5 Phases)

Follow these phases in order. Do not skip gates.

### Phase 1 — Discovery Interview

Ask **4–6 focused questions** in a single concise message (skip questions already answered by the user's prompt or existing repo context):

1. **Core goal & v1 flows**: What problem does this solve, and what are the top 2–3 must-have user flows for v1?
2. **Audience & scale**: Who uses it (just you, a small team, hundreds of users, 100k+ users), and how many developers will maintain it?
3. **Platform & constraints**: Web, CLI, desktop, mobile, or API? Any hosting, budget (e.g., free tier, local-only), or tech stack constraints?
4. **Data & integrations**: What data must persist (relational tables, documents, files/media, time-series)? Does it need real-time updates, auth, payments, or external/AI APIs?
5. **Top 2 quality priorities**: Pick two that matter most right now—MVP speed, low cost, long-term maintainability, security/privacy, performance, or offline support.

*If requirements are already unambiguous, state your inferred answers explicitly as assumptions and move directly to Phase 2.*

---

### Phase 2 — Options & Trade-off Matrix

Consult `references/architecture-checklist.md` (Architecture Style & Data Store Selectors) and propose **2 concrete options** (at most 3 when a genuinely distinct third path exists):

- **Option A (Recommended — Pragmatic / Right-Sized)**: Best fit for stated v1 goals, constraints, and growth path.
- **Option B (Alternative — Ultra-Lean or Scale-First)**: Either a simpler setup for fastest validation, or a more decoupled setup if scale/isolation is prioritized.

Compare them in a compact table:

| Dimension | Option A (Recommended) | Option B |
| :- | :- | :- |
| Architecture style & stack | | |
| Complexity | Low / Medium / High | |
| Time-to-MVP | | |
| Operational cost | | |
| Scaling ceiling | | |
| Main risk | | |
| Best fit | | |

**GATE**: Stop after presenting the options and wait for the user to choose or adjust an option before producing the detailed blueprint.

---

### Phase 3 — Architecture Blueprint

Once the user selects an option, deliver all 6 sections concisely:

1. **System & Component Diagram**: A clean Mermaid `flowchart` (or ASCII diagram for terminal-only outputs) showing clients, core modules/services, data stores, and external integrations.
2. **Layer & Dependency Rules**: Explicitly state allowed and forbidden import directions so coupling stays controlled.
   - Example: `UI / Transport -> Application (Use Cases) -> Domain (Core Rules) <- Infrastructure (DB / External Adapters)`
   - State clearly what must *not* happen (e.g., UI components must not query the database directly; Domain must not import framework/SDK types).
3. **Data Model & State Ownership**:
   - Core entities, key relationships, and primary identifiers.
   - Source of truth for each piece of state (database vs. client state vs. cache/queue) and lifecycle/retention rules.
4. **Module & Folder Layout**: Feature/domain-oriented directory tree (prefer grouping by business capability over giant technical-layer buckets once a project grows beyond trivial scripts), with a 1-line responsibility note per directory.
5. **Cross-Cutting Baseline**:
   - **Auth & Authz**: Where identity is verified and where permissions are enforced.
   - **Validation & Contracts**: Schema validation at every external boundary (HTTP, CLI args, queues, webhooks).
   - **Error Handling & Observability**: Centralized error mapping, structured logs, correlation IDs where needed, health checks.
   - **Secrets & Config**: All secrets in `.env`/secret manager (never committed or hardcoded); typed config validation at startup.
   - **Testing & Deployment**: What gets unit vs. integration vs. end-to-end tests, and how the system builds/deploys.
6. **Architecture Decision Records (ADRs)**: Write compact `Context -> Decision -> Consequences` entries for the 3–5 highest-impact, hardest-to-reverse choices (stack, database, auth boundary, deployment model).

---

### Phase 4 — Pre-Flight Adversarial Review

Read `references/architecture-checklist.md` and audit your Phase 3 blueprint against it:

- Check for single points of failure, leaky abstractions, data/query bottlenecks, missing authorization checks, secret exposure, and premature complexity.
- Surface the **top 3 concrete risks** in this design and give a practical mitigation for each. Adjust the blueprint if any high-severity flaw is found.

---

### Phase 5 — Save & Handoff

1. Propose saving the finalized blueprint to `docs/architecture/ARCHITECTURE.md` (and appending a concise architecture summary + ADR links to the project's context file if it has one). Wait for user confirmation before writing files if write rules require approval.
2. Once approved and saved, hand off cleanly to implementation planning (for example, a planning skill if one is installed) to break the blueprint into verifiable implementation tasks.

---

## Brownfield Mode (Auditing or Refactoring an Existing Codebase)

When asked to review, fix, or restructure an existing codebase's architecture:

1. **Map reality first**: Inspect entrypoints, directory layout, module imports, data stores, and external integrations. Document the *actual* dependency graph (not the intended one).
2. **Identify structural smells**: Circular dependencies, God modules/files, business logic trapped inside UI/controllers, direct DB/SDK calls scattered across layers, inconsistent state ownership, or missing boundary validation.
3. **Prioritize high-leverage seams**: Rank issues by blast radius and change frequency—fix hotspots that actively block velocity or reliability first.
4. **Propose incremental migration**: Favor **Strangler Fig** / seam-extraction steps (introduce an interface/adapter at the boundary, migrate callers gradually, delete legacy path only after verification) over risky big-bang rewrites.

---

## Architectural Guardrails During Implementation

Keep these invariants intact whenever writing or reviewing code after the architecture is approved:

- **Adapter boundary**: Wrap third-party SDKs, payment/email/AI providers, and database clients behind thin internal adapters so provider swaps stay localized.
- **Boundary validation**: Parse and validate every untrusted input (API payloads, URL params, file uploads, env vars) at the entry boundary before passing data inward.
- **Cohesive modules**: Split files or modules that mix unrelated responsibilities or accumulate multiple reasons to change.
- **Explicit state & errors**: Avoid hidden global mutable state; propagate or map errors explicitly rather than swallowing failures silently.
- **Zero leaked secrets**: Never hardcode credentials, tokens, or connection strings; never log sensitive payloads.
