---
description: Check for pending database migrations and provide Lovable prompts to apply them.
---

# Apply Database Migration

Before submission, read `../skills/lovable/references/prompt-authorization.md` and use
`../skills/lovable-deploy/SKILL.md`. Resolve neutral `deploy.yolo_mode` before legacy status;
explicit false overrides legacy on. Apply migration approval gates and transport selection from
the neutral configuration. The legacy steps below do not override these rules.


Check for pending migrations and generate a **minimal** Lovable apply prompt.
Read `../skills/lovable/references/migration-tracking.md` and
`../skills/lovable/references/credit-efficiency.md` first. Prepare SQL locally;
the Lovable prompt only applies already-synced files.

## Instructions

1. **Detect the current system**:
   - `drizzle/migrations/meta/_journal.json` present → current Lovable Cloud (Drizzle).
   - Only `supabase/migrations/` → earlier setup.
   - Both → the project moved to Drizzle; add **new** files only under Drizzle. Historical
     `supabase/migrations/` files may be drift if they are not in the journal.

2. **List pending files**:
   - Drizzle: every `drizzle/migrations/*.sql` listed in `_journal.json`, compared with
     migrations already applied (Cloud Database view, free `get_database_status`, or a
     `SELECT`-only query of the applied-migration record). A SQL file without a journal
     entry will be ignored — report it, do not assume it will run.
   - Earlier setup: files in `supabase/migrations/` that you are about to ask Lovable to
     apply, named explicitly.
   - Also list `supabase/migrations/` files that are **not** in the Drizzle journal when
     both folders exist (drift). Do not apply those as a surprise.

3. **Show migration content** for review:

```sql
-- Migration: [filename or journal tag]
[SQL content]
```

4. **Warn about destructive operations**:
   - Check for: DROP, DELETE, TRUNCATE, ALTER...DROP, type changes, required columns
     without defaults.
   - If found:

```
⚠️ **Destructive or backward-incompatible operation detected!**
This migration contains: [operation]
Ensure you have a backup before proceeding, then apply, test, and publish if the tests pass.
```

5. **Do not apply the SQL yourself.** Never run it through `query_database`, the SQL
   editor, or another raw client. Those writes are not recorded as migrations.

6. **Generate a minimal apply prompt** (Build mode / `send_message` only — not Plan
   mode, not Chat mode):

```
📋 **LOVABLE PROMPT:**
> "Apply only these already-synced pending Drizzle migrations: [tags]. Perform only this apply (and refresh generated types if required). Do not inspect, refactor, test, or change unrelated files. Return the outcome for each migration."
```

For an earlier `supabase/migrations/` project, name the exact filename.

7. **Before applying or publishing**, list unexpected pending journaled migrations
   (including ones added weeks earlier) and include them in the same apply. A later
   structure change will apply all of them together. Do not leave journaled, unapplied
   Drizzle migrations sitting on `main`. After the apply, test; if the tests pass, publish.

8. **Verify with free or local checks**, not a second charged prompt, unless those
   reads are unavailable. A timeout does not mean the run failed — check before retrying.

9. **Remind about project docs**: if new tables were created, update the tables section
   of the generated project context.

## Check for Yolo Mode

After generating the prompt, check if yolo mode is enabled:

1. **Read CLAUDE.md / `.lovable-agent/config.json`:**
   - Resolve `deploy.yolo_mode` before legacy Status, as in the preamble.
   - Extract Testing and Debug Mode settings.
   - Honor `deploy.confirm_migrations` and destructive-operation confirmation.

2. **If YOLO is on** (and migration confirmation gates pass):
   - Activate yolo skill (see `/skills/yolo/SKILL.md`)
   - Wait for GitHub → Lovable sync
   - Submit only the minimal apply prompt
   - Confirm application with free/local checks
   - Run tests if `Testing: on`
   - Show deployment summary
   - **Exit** (don't show the manual prompt as the only output)

3. **If YOLO is off** or a confirmation gate applies:
   - Show the manual prompt
   - Do not tell the user to enable YOLO just to skip approval of a destructive migration
