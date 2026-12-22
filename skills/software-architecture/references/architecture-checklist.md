# Architecture Reference & Pre-Code Checklist

Use this reference during **Phase 2 (Options & Trade-offs)** and **Phase 4 (Pre-Flight Adversarial Review)** of the `software-architecture` skill.

---

## 1. Architecture Style Selector

| Style | Use When | Avoid When |
| :- | :- | :- |
| **Script / CLI Tool** | Single-user automation, batch jobs, developer utilities, local pipelines. | Multi-user state, concurrent web requests, or long-lived background workers are needed. |
| **Simple Monolith** | Early MVP, small CRUD app, single developer, fast iteration is priority #1. | Multiple domains already collide in one codebase or distinct scaling profiles exist. |
| **Modular Monolith (Default)** | Most web apps, SaaS, internal tools, and growing products (1–15 devs). Clean module folders + explicit internal interfaces in one deployable unit. | Teams genuinely need independent deploy cadences or hard runtime/language isolation per service. |
| **SPA / Mobile + API (or BFF)** | Rich interactive client (React/Next/mobile) talking to a dedicated backend or Backend-for-Frontend aggregating multiple upstream sources. | Server-rendered pages suffice and a separate frontend/API split only adds auth and CORS overhead. |
| **Queue / Event-Driven Worker** | Long-running tasks (>5s), bursty workloads, email/media/AI pipelines, webhooks needing retries and idempotency. | Synchronous request-response is fast (<500ms) and simpler without a broker. |
| **Microservices** | Large orgs (many independent teams), strict regulatory/fault isolation, or radically different scaling/runtime requirements per component. | Small teams or early products—distributed debugging, network latency, and schema coordination slow delivery dramatically. |

---

## 2. Data Store Selector

| Store | Use When | Avoid When |
| :- | :- | :- |
| **SQLite** | Local apps, single-node tools, embedded DBs, read-heavy small/medium apps with simple backups. | High concurrent write throughput across multiple app instances is required. |
| **PostgreSQL (Default Server DB)** | Relational entities, transactions (ACID), complex queries, auth/billing, and most production web backends. | Data is purely ephemeral key-value or massive unstructured blob storage. |
| **Document / NoSQL** | Rapidly varying schemas per record, hierarchical self-contained documents, or specific cloud-native scale patterns. | Core workflows require joins, referential integrity, or multi-entity transactions. |
| **Redis / In-Memory KV** | Ephemeral cache, rate limiting, short-lived sessions, distributed locks, lightweight job queues. | Used as the sole primary source of truth for durable business data. |
| **Object Storage (S3 / R2 / Blob)** | User uploads, images, audio/video, PDFs, backups, large static artifacts. | Storing tiny frequently-updated relational rows. |

---

## 3. Pre-Code Quality Checklist

Run through these five areas before approving or finalizing an architecture blueprint:

### Boundaries & Coupling
- [ ] Dependency direction is acyclic and explicit (core domain does not import UI or DB drivers).
- [ ] Modules are organized around business capabilities/features rather than dumping everything into giant shared folders.
- [ ] External APIs and SDKs sit behind thin adapter modules so they can be mocked in tests and swapped later.

### Data & State
- [ ] Every piece of state has a single, clear **source of truth**.
- [ ] Mutating operations are idempotent where retries can occur (webhooks, queues, payments).
- [ ] Database migrations / schema evolution strategy is defined from day one.
- [ ] Unbounded lists have pagination/limits; N+1 query patterns are avoided on hot paths.

### Security & Secrets
- [ ] Authentication (who you are) and authorization (what you can access) are checked at every protected boundary, including object-level ownership checks.
- [ ] All external inputs are validated with strict schemas; outputs are sanitized against injection/XSS.
- [ ] Secrets live only in environment variables or a secret manager—never in code, client bundles, or git history.
- [ ] Least privilege applied to DB roles, API tokens, and file/bucket permissions.

### Reliability & Observability
- [ ] External calls have explicit timeouts, bounded retries (with backoff), and graceful failure paths.
- [ ] Errors are caught at boundaries and returned in a consistent format without leaking internal stack traces to end users.
- [ ] Structured logs include request/job context (without logging tokens, passwords, or PII).

### Evolvability & Cost
- [ ] No speculative abstractions (no plugin systems, multi-region replication, or event buses without a real requirement).
- [ ] Hosting/API costs scale predictably (rate limits, payload caps, and AI/external API spend guards are considered).
- [ ] There is a clear test strategy covering core domain logic (unit) and critical boundary flows (integration).

---

## 4. Lightweight ADR Template

Record major architectural choices briefly so future maintainers (and AI agents) know *why* a decision exists:

```markdown
### ADR-NNN: <Short Decision Title>
- **Status:** Proposed | Accepted | Superseded by ADR-XXX
- **Date:** YYYY-MM-DD
- **Context:** What problem, requirement, or constraint forced this decision?
- **Decision:** What concrete choice did we make?
- **Alternatives Considered:** What else was evaluated and why was it rejected?
- **Consequences:** What becomes easier, harder, or constrained because of this choice?
```
