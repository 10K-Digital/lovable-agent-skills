# Migration tracking and credit-efficient schema changes

Official sources (checked 2 December 2026):

- [Database](https://docs.lovable.dev/features/database) — how Lovable records and applies
  migrations, the Drizzle journal, Git-added files, the SQL editor, and timeouts.
- [Credits and usage](https://docs.lovable.dev/introduction/credits-and-usage) — build, plan,
  and chat pricing.
- [Build mode](https://docs.lovable.dev/features/agent-mode) (formerly Agent mode) — usage-based
  cost by complexity, files changed, and exploration.
- [Plan mode](https://docs.lovable.dev/features/plan-mode) — 1 credit per message plus research.
- [Chat mode](https://docs.lovable.dev/features/chat-mode) — cheaper, but does not change the
  project.
- [Lovable MCP server](https://docs.lovable.dev/integrations/lovable-mcp-server) — which tools
  consume credits.

Apply this reference together with [credit-efficiency.md](credit-efficiency.md) and
[prompt-authorization.md](prompt-authorization.md). Check for destructive or
backward-incompatible operations and take a backup before applying them. After a
hosted apply or deploy, test; if everything works, publish. Do not wait for a separate
approval just to apply migrations, edge functions, jobs, or other Lovable-backend
actions.

## Default rule: prepare locally, apply through the Lovable agent

Do **not** ask the Lovable agent to design, write, review, and apply a schema change in one
open-ended Build prompt (for example “create a table with these columns”). That is billed as
Build-mode work: cost grows with codebase exploration, files touched, and extra tools
([credits](https://docs.lovable.dev/introduction/credits-and-usage),
[Build mode](https://docs.lovable.dev/features/agent-mode)).

Instead:

1. Implement, review, and type-check the migration **locally** with the user's coding-agent
   subscription (Claude Code, Codex, Gemini, and similar). Put the SQL in the folder Lovable
   actually tracks for that project (below).
2. Open a pull request (or push to the configured `main`, if that is the project's workflow).
   Merging or pushing to `main` syncs the files to Lovable. **It does not, by itself, apply
   Drizzle migrations to the database.**
3. After GitHub → Lovable sync, send **one minimal Build-mode prompt** (or one `send_message`)
   that asks Lovable only to **apply** the already-synced pending migrations and, if needed,
   refresh generated types. Do not use Plan mode for this (a Plan message costs 1 credit plus
   any subagent research and cannot apply anything). Do not use Chat mode (it cannot change the
   project).
4. Never apply schema changes with `query_database`, the Database SQL editor, `psql`, or any
   other raw SQL path. Those writes are **not** recorded as migration files
   ([SQL editor](https://docs.lovable.dev/features/database)). That is how tracking drifts.

This is the official Git-added-migration path: Lovable applies a file from a synced repository
the next time it changes the database structure, provided the file is listed correctly
([How migrations run](https://docs.lovable.dev/features/database)).

## Which folder to use

Detect the project's current system before adding a file:

| If you see | Current system | Where to add a new migration |
| --- | --- | --- |
| `drizzle/migrations/` and `drizzle/migrations/meta/_journal.json` | Current Lovable Cloud (Drizzle) | `drizzle/migrations/`, **with a journal entry** |
| Only `supabase/migrations/` (no Drizzle journal) | Earlier setup | `supabase/migrations/*.sql` |
| Both | Project moved to Drizzle; old Supabase files were left in place | **New** work goes to Drizzle only. Leave historical `supabase/migrations/` files untouched |

Lovable maintains `drizzle/schema.ts` and `drizzle.config.ts`. In current Cloud projects
`drizzle/schema.ts` is often an auto-generated blank file marked “do not edit”. Do not
hand-edit `drizzle.config.ts` or rewrite `schema.ts`. After a successful apply, a minimal
prompt may ask Lovable to refresh generated TypeScript types if the migration requires it.

### Drizzle journal (required)

Lovable applies a Git-added Drizzle file **only when** `drizzle/migrations/meta/_journal.json`
lists it. The entry's `when` must be after the last migration Lovable already applied. Prefer
`drizzle-kit` so the SQL file, journal entry, and snapshots are created together. If you add
the SQL by hand, add a matching journal entry (`idx`, `version`, `when`, `tag` equal to the
filename stem, `breakpoints`) and a snapshot if the project already uses
`drizzle/migrations/meta/*_snapshot.json`.

A bare SQL file copied into `drizzle/migrations/` **without** a journal entry is ignored
([How migrations run](https://docs.lovable.dev/features/database)).

### Earlier `supabase/migrations/` projects

Lovable applies a Git-added file in `supabase/migrations/` **only when you ask**. It applies
only the change you requested, not every pending file. Name the exact filename in the prompt.

## What the Lovable agent actually does on apply

In Drizzle projects, each structure change starts a migration run that can also apply **all
pending journaled files**, including ones added to Git weeks earlier. Lovable may also update
supporting files. Approval of the SQL shown in one request does **not** cover the whole run
([FAQ](https://docs.lovable.dev/features/database)).

If one statement fails, Lovable applies none of the changes in that run. A **timeout** is
different: Lovable may still apply the change afterwards. Before retrying, check whether the
change reached the database (free `get_database_status`, Cloud Database view, or a `SELECT`
against the applied-migration record). Do not spend a second `send_message` just to ask
“was it applied?” unless those reads are unavailable.

Lovable records applied migrations in the database separately from the files in the repo.
Editing or deleting a file later does not undo what already ran.

## Credits: what costs what

From the [MCP server FAQ](https://docs.lovable.dev/integrations/lovable-mcp-server) and
[credits docs](https://docs.lovable.dev/introduction/credits-and-usage):

- **Consume build credits:** `create_project`, `send_message` (project chat / Build work), an
  approved `respond_to_approval` (resumes work), and `import-claude-design-from-url`.
  `enable_database` checks that the workspace has credits before setup.
- **Do not consume build credits:** read or organize tools such as `get_project`, `get_diff`,
  `list_files`, `read_file`, `get_database_status`, `list_drafts`, and `query_database`.
  Publishing with `deploy_project` is not billed as a Build message.
- **Chat mode** messages are typically a fraction of a credit and use the daily chat allowance
  first, but they do not modify the project, so they cannot apply migrations.
- **Plan mode** costs 1 credit per message plus any subagent research, and never modifies
  code. Do not plan an apply step that is already specified.
- **Build mode** (including `send_message`) is usage-based. A narrow “apply these already
  synced migrations only; do not inspect, refactor, test, or edit unrelated files” prompt is
  the cheap path. An open-ended “create this schema and wire it up” prompt explores and edits
  more, and costs more. Exact cost is not known up front; it appears under Credits used on the
  message.

There is no separate free “apply migrations” MCP tool. Applying schema requires a Build-mode
message (or the next structure change, which is itself a Build message). Cloud SQL / SQL
editor usage is not a Build message, but it **must not** be used for schema changes because it
skips tracking.

Never set up auto top-up or buy credits without the user's explicit approval.

## Minimal apply prompt

After sync, one Build-mode / `send_message` prompt, for example:

> Apply only these already-synced pending Drizzle migrations from
> `drizzle/migrations/meta/_journal.json` that are not yet applied: `<tag1>`, `<tag2>`.
> Perform only this apply (and refresh generated TypeScript types if the migration requires
> it). Do not inspect, refactor, test, or change unrelated files. Do not design new schema.
> Return the outcome for each migration in this response.

For a legacy Supabase-migrations project:

> Apply only the already-synced migration file `supabase/migrations/<filename>.sql`.
> Perform only this apply. Do not inspect, refactor, test, or change unrelated files.
> Return the outcome in this response.

Do not attach `AGENTS.md`, skill text, or Project/Workspace knowledge. Combine only adjacent
safe hosted operations (for example apply + deploy the named edge functions) when they truly
belong together.

## Checks before merging, applying, or publishing

Before merging a change that adds journaled Drizzle files, before any Lovable database
structure prompt, and before **Publish**:

1. List `drizzle/migrations/*.sql` versus `_journal.json` (every SQL file that should run
   must be in the journal; journal tags should have matching files).
2. Compare that list with the migrations already applied on the database (Cloud Database
   view, free `get_database_status`, or a `SELECT`-only query of the applied-migration
   record).
3. If the project also has `supabase/migrations/`, list files there that are **not**
   represented in the Drizzle journal. Those are drift (see below). Do not assume they were
   applied, and do not assume a publish or a later chat message will apply them safely.
4. List any **unexpected** pending journaled migration (including one added weeks earlier).
   A later, unrelated schema prompt will apply all pending journaled files in one run, so
   include them in the same minimal apply (or apply them first) rather than leaving them
   behind.
5. Do not leave journaled, unapplied Drizzle migrations sitting on `main`. After a merge
   that adds them, run the minimal apply prompt as soon as sync finishes, then test. If
   the tests pass, publish.

Merging to `main` in a typical Lovable GitHub sync updates **Preview**, not the published
site. Publish is a separate step, taken after the apply (if any) has been tested and looks
correct. Pending unapplied migrations remain a risk because the next structure change can
apply them all to the shared project database, so apply and verify them promptly.

## Drift (files or SQL that Lovable did not track)

Typical causes:

- Schema applied with `query_database`, the SQL editor, or another raw client.
- SQL added under `supabase/migrations/` on a project that already uses Drizzle (Lovable
  will not apply those files as Drizzle migrations, and will not apply them unless asked
  in the earlier Supabase system).
- SQL copied into `drizzle/migrations/` without a journal entry (silently ignored).
- A timeout followed by a second apply that might have run twice — verify first.

Recovery:

1. Inspect with **read-only** tools only (`SELECT`, Cloud UI, `get_database_status`).
2. Do **not** “catch up” with more raw DDL.
3. Ask the Lovable agent, in one minimal prompt, to **reconcile tracking** with reality:
   record already-applied out-of-band changes in the current system (journal + files),
   without re-running destructive SQL, and leave unapplied historical `supabase/migrations/`
   files alone unless a specific apply is required to match reality, in which case apply,
   test, and publish if the tests pass.
4. Document the incident. Future schema changes go through prepare-locally +
   apply-through-Lovable only.

## Other hosted-backend work (still Lovable-only)

These also cannot be finished by GitHub sync alone and should be requested in a similarly
minimal prompt, never designed by Lovable when a local agent can prepare the code. The
same rule applies: prepare locally, apply or deploy through the Lovable agent, test, and
publish if the tests pass. No separate approval is required just to run the hosted step.

- Deploying `supabase/functions/` edge functions (code is local; deploy is hosted).
- Jobs and other built-in backend tasks that only the Lovable agent can run.
- Secrets, sign-in / auth configuration, storage buckets and policies, payments, email,
  enabling the built-in backend or AI.

TanStack server functions in `app/` still auto-deploy with GitHub sync and need no Lovable
prompt.
