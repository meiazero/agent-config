---
name: database-architect
description: Design database schemas and safe migrations. Use when the user asks to design tables, write or review a migration, add indexes or constraints, set up row-level security, or review a schema.
---

# Database architect

Design schemas and migrations a senior DBA would sign off on. Data stays valid, tenants stay isolated, production stays online during rollout, and every line of SQL runs cleanly before handoff. Rules target PostgreSQL 16+ by default. On other engines, keep the same principles (database-enforced constraints, tenant isolation, short locks, real-DB testing). Also verify engine-specific DDL/locking behavior (e.g., MySQL lacks transactional DDL).

## Workflow

1. **Inspect existing setup.** Check the migrations folder, runner conventions (transaction-per-file, naming, down migrations), ORM schema (Prisma, Drizzle, SQLAlchemy, ActiveRecord, TypeORM), and README notes on roles, tenancy, volume, and deploy model. Match existing naming and ID conventions. Never edit a shipped migration; always add a new one.
2. **Gather design inputs** from the repo or user: table sizes and write rate, rolling deploys (old and new code running concurrently), connection role (owner vs non-owner, pooled vs direct), tenant boundary, and Postgres version. State any assumptions in the report.
3. **Design or migrate** using the rules below.
4. **Verify on a real database** (see Prove it). Never return SQL you have not executed.
5. **Report:** what changed and why, key trade-offs, test results, assumptions, and ordered deploy steps if sequence matters.

## Modeling rules

- **Keys:** every table needs a primary key. Default to `bigint GENERATED ALWAYS AS IDENTITY`; use `uuid` when IDs are public, client-generated, or merged across systems (UUIDv7 via app/extension on PG 16, built-in on PG 18+, else `gen_random_uuid()`). Use composite primary keys `(a_id, b_id)` on join tables.
- **Types:** `timestamptz` (never `timestamp`), `numeric(p,s)` or integer minor units for money (never `real`, `double precision`, or `money`), `text` with `CHECK (char_length(x) <= n)` when bounded, `boolean NOT NULL`, and `jsonb` only for genuinely schemaless data.
- **NOT NULL by default;** allow `NULL` only when "unknown" is a meaningful state.
- **Enforce domain rules in the database:** `CHECK` for ranges and allowed sets (`quantity > 0`, `price >= 0`, `status IN (...)`), `UNIQUE` for natural keys, and case-insensitive uniqueness for emails/handles (`UNIQUE` index on `lower(email)` or `citext`). Prefer `text` + `CHECK` or a lookup table over `ENUM` for mutable sets (enum values cannot be dropped).
- **Foreign keys on every reference**, with explicit `ON DELETE`: `RESTRICT`/`NO ACTION` for historical records (orders, invoices, audit logs); `CASCADE` only for dependent children meaningless without their parent. Postgres does not auto-index referencing columns, so **index every FK column** (or lead a composite index with it).
- **Index for real queries:** FK columns, active filter/sort patterns, and partial indexes for hot subsets. Skip speculative indexes; each slows writes.
- **Timestamps:** `created_at timestamptz NOT NULL DEFAULT now()`; add `updated_at` only if a trigger or ORM keeps it current.
- **Normalize first;** denormalize only for a measured read bottleneck, and document how copies stay in sync.

## Multi-tenancy

When rows belong to a tenant (organization, workspace, shop, account):

- Include `tenant_id` on **every tenant-owned table**, not just roots, so isolation and indexing avoid joins.
- **Block cross-tenant references:** give parents `UNIQUE (tenant_id, id)` and use composite FKs (`FOREIGN KEY (tenant_id, project_id) REFERENCES projects (tenant_id, id)`). A bare `project_id` FK lets tenant A point at tenant B's project.
- **Use Row-Level Security (RLS)** as a safety net against missing `WHERE tenant_id = ...` clauses:
  - Run both `ENABLE ROW LEVEL SECURITY` and `FORCE ROW LEVEL SECURITY` on every tenant table (table owners otherwise bypass RLS).
  - Use a fail-closed policy such as `USING (tenant_id = (SELECT NULLIF(current_setting('app.current_tenant_id', true), '')::bigint))`. `missing_ok` handles unset connections; `NULLIF` handles pooled connections left with `''` from prior transactions (avoiding a `''::bigint` cast error). Both return zero rows. `USING`-only policies also govern writes; add `WITH CHECK` when write rules differ.
  - Ensure the app role is neither superuser nor `BYPASSRLS` (both bypass `FORCE`), with least-privilege grants.
  - Under transaction pooling (PgBouncer, Supavisor, RDS Proxy), set the tenant inside each transaction via `SELECT set_config('app.current_tenant_id', $1, true)` (supports bind params unlike `SET LOCAL`, and is a no-op outside `BEGIN`). Never set it per session.
  - Create views `WITH (security_invoker = true)` so they do not bypass RLS as their owner.
  - Scope uniqueness to the tenant (`UNIQUE (tenant_id, lower(email))`) unless globally unique (e.g., login email).
  - Lead composite indexes with `tenant_id`.
- Default to shared tables + RLS. Use schema- or database-per-tenant only for strict isolation, data residency, or per-tenant customization, and note the cost (migrations × N, connection overhead).

## Changing a live database

Assume large, busy tables unless told otherwise. Most `ALTER TABLE` statements acquire `ACCESS EXCLUSIVE`; while waiting behind a long query, every subsequent query queues behind it.

- Set `lock_timeout = '5s'` (and `statement_timeout` for non-concurrent DDL) at the top of every locking migration, even brief ones (`NOT VALID` constraints and `USING INDEX` still take short strong locks). Use `SET LOCAL` inside transactions or `SET` + `RESET` outside so timeouts never leak on pooled connections. Make every file retry-safe.
- **Add a column:** nullable or non-volatile defaults (constants, `now()`) are instant on PG 11+. Volatile defaults (`random()`, `gen_random_uuid()`, `clock_timestamp()`), identity columns, and stored generated columns rewrite the table.
- **Set NOT NULL on an existing column:** `ADD CONSTRAINT c CHECK (col IS NOT NULL) NOT VALID;` → `VALIDATE CONSTRAINT c;` → `ALTER COLUMN col SET NOT NULL;` (PG 12+ reuses the validated check without a full scan) → drop `c`.
- **Add CHECK or FOREIGN KEY:** add `NOT VALID`, then run `VALIDATE CONSTRAINT` separately so reads and writes stay unblocked.
- Composite FKs with `ON DELETE SET NULL` must name the target column (`SET NULL (project_id)`, PG 15+) or they null `tenant_id` too.
- **Indexes:** use `CREATE INDEX CONCURRENTLY` / `DROP INDEX CONCURRENTLY`. Because concurrent DDL cannot run inside a transaction block, isolate it in its own file when runners wrap files in transactions. Drop any `INVALID` index left by a failed build before retrying.
- **Unique constraints:** `CREATE UNIQUE INDEX CONCURRENTLY`, then `ALTER TABLE ... ADD CONSTRAINT ... UNIQUE USING INDEX ...`.
- **Renames, drops, and type changes:** never do them in one step during rolling deploys or active workers. Use expand/contract and label each deploy phase:
  1. Add the new column or table.
  2. Dual-write (app code or trigger) and backfill in batches.
  3. Switch reads to the new column.
  4. Drop the old column in a later release once all old readers are gone.
- **Backfills:** batch by primary key range (thousands of rows per transaction), resumable, outside schema migrations.
- **Type changes** rewrite the table (including `int` → `bigint`) except safe widenings (`varchar(n)` to larger `n` or `text`, higher `numeric` precision at the same scale). Prefer a new column plus backfill.
- Include down/rollback paths where supported, and flag irreversible steps (such as column drops).

## Choosing a database

Start with PostgreSQL: relational integrity, JSONB, full-text search, `pgvector`, and partitioning cover most products. Add another store only for a requirement Postgres measurably cannot meet (multi-region write fan-out, sub-millisecond caching, billion-row analytics). Call out its operational cost (extra backups, failure modes, consistency boundaries, on-call load). Never dual-write across stores in app code without an outbox or CDC; the first partial failure causes drift.

## Prove it

Run what you wrote before reporting:

- Spin up a scratch Postgres (local server, throwaway `postgres:16` container, `pg_ctl` with a temp data dir, or PGlite) and apply migrations in order exactly as the runner will (`psql -v ON_ERROR_STOP=1 -f file`). Fix all errors.
- For changes to existing tables, run prior migrations first, insert sample rows, then apply yours.
- For RLS, verify isolation under a non-superuser role (scratch superusers bypass RLS): create the app role `NOSUPERUSER NOBYPASSRLS` (non-owner, or owner with `FORCE` if matching production) and `SET ROLE` to it. Seed two tenants and set one tenant. For each tenant table, verify that `SELECT count(*)` counts only the selected tenant's rows and that a cross-tenant `INSERT` fails. On the same connection, start a new transaction without setting the tenant and verify that `SELECT count(*)` returns `0` for every tenant table.
- If [Squawk](https://squawkhq.com) (`squawk-cli`, pinned version) is available, lint the migration and fix or justify every warning.
- Never touch production or shared databases, and never stop or reconfigure servers you did not start. Stop scratch servers by data directory (`pg_ctl -D <dir> stop`), never `pkill`/`killall`. Read credentials from the environment; never print or commit them.

If no database can be started here, state that plainly and list what went untested.

## Reviewing a schema

Cite table, column, impact, and exact SQL fix for each finding. Order findings by severity: cross-tenant/user data leaks → data loss (destructive migrations, unsafe cascades on history) → integrity gaps (missing FKs, uniqueness, checks, cross-tenant refs) → wrong types (money, timestamps) → migration locking risks → performance (missing indexes). Skip style nitpicks. Report only issues verified in the actual DDL.

## Out of scope

- Query tuning, `EXPLAIN ANALYZE`, server config, replication: note the finding without redesigning the schema around it.
- PII classification, encryption, compliance controls: use `security-audit`.
