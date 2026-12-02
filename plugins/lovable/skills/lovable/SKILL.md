---
name: lovable
description: |
  Integration skill for Lovable.dev projects. Activates when working with:
  - Lovable.dev projects with GitHub sync
  - Supabase Edge Functions that need deployment
  - Database migrations for Lovable Cloud
  - Projects with supabase/ directory structure
  - Any mention of "Lovable", "deploy edge function", "apply migration"
  - Lovable drafts (creating, reviewing, accepting, or rejecting a draft)
  
  Provides exact Lovable prompts for backend operations that can't be done via GitHub alone.
---

# Lovable Integration Skill

For initialization or reinitialization, use `../init/SKILL.md`. Before submitting any Lovable
prompt, apply [prompt authorization](references/prompt-authorization.md): YOLO on grants standing
authorization; generic confirmation rules apply when YOLO is off.

Apply [credit efficiency](references/credit-efficiency.md) and
[migration tracking](references/migration-tracking.md) before interacting with Lovable. Perform
all possible work locally, use browser Cloud pages rather than MCP/chat to inspect backend state,
and consolidate indispensable hosted operations into one minimal prompt. Prepare migration files
locally in the tracked folder and ask the Lovable agent only to apply them.

This skill enables Claude Code to work effectively with Lovable.dev projects while respecting Lovable's deployment requirements.

## When to Use This Skill

Activate when:
- User mentions "Lovable" or "lovable.dev"
- Project has `supabase/` directory with Edge Functions
- User asks to deploy edge functions
- User creates database migrations
- User asks about Lovable Cloud or backend deployment
- Project appears to be a Lovable project (React + Supabase structure)

## Project Architecture Types

Lovable supports two architectures. **Always detect which one you're working with** before giving advice.

### Detecting Architecture

Check the root directory of the user's project:
- `app.config.ts` present → **TanStack Start** (new, SSR — post-April 2026)
- `vite.config.ts` present → **Vite SPA** (legacy, CSR — pre-April 2026)

Both are fully supported. Old projects remain on Vite and receive no forced migration.

---

## Vite SPA Architecture (Legacy)

Projects created before April 2026. Client-side rendering only.

### What Syncs Automatically (Vite SPA)

✅ Edit freely and push to `main`:
- `src/` - All React components, pages, hooks, utils
- `public/` - Static assets
- Config files - `vite.config.ts`, `tailwind.config.js`, `tsconfig.json`
- `package.json` - Dependencies
- `supabase/functions/*/index.ts` - Edge Function **code** (not deployment)
- `supabase/migrations/*.sql` - Legacy or historical migration **files** (not application)
- `drizzle/migrations/` and `drizzle/migrations/meta/_journal.json` - Current Cloud migration **files** (not application; journal entry required)

### What Requires Lovable Deployment (Vite SPA)

⚠️ After editing, provide Lovable prompt:

| Change Type | Lovable Prompt |
|-------------|----------------|
| Edge Function code | `"Deploy the [name] edge function"` |
| All Edge Functions | `"Deploy all edge functions"` |
| New migration file already in the repo | Minimal apply prompt in [migration-tracking.md](references/migration-tracking.md) (do not ask Lovable to design the schema) |
| New table or other schema change | Prepare the SQL locally in the tracked folder, sync, then the same apply prompt |
| RLS policy | `"Enable RLS on [table] allowing [who] to [what]"` |
| Storage bucket | `"Create a [public/private] bucket called [name]"` |
| Secret/env var | Manual: Cloud → Secrets → Add |

---

## TanStack Start Architecture (New Projects)

Projects created after April 2026. Full server-side rendering (SSR) via TanStack Start.

### Key Differences from Vite SPA

- Routes are **file-based** in `app/routes/` (not React Router in `src/App.tsx`)
- Config file is `app.config.ts` (not `vite.config.ts`)
- **Server functions** (`createServerFn`) let server-side logic live directly in component files — no edge function needed for simple server logic
- Files named `*.server.ts` are server-only and never sent to the browser
- Pages are rendered as complete HTML on the server before reaching the browser

### What Syncs Automatically (TanStack Start)

✅ Edit freely and push to `main`:
- `app/` - All routes, components, server functions, layouts
- `app/routes/` - File-based route pages
- `public/` - Static assets
- `app.config.ts`, `tailwind.config.js`, `tsconfig.json` - Config files
- `package.json` - Dependencies
- `app/**/*.server.ts` - TanStack server functions (**auto-deploys, no Lovable prompt needed**)
- `supabase/functions/*/index.ts` - Supabase Edge Function **code** (not deployment)
- `supabase/migrations/*.sql` - Legacy or historical migration **files** (not application)
- `drizzle/migrations/` and `drizzle/migrations/meta/_journal.json` - Current Cloud migration **files** (not application; journal entry required)

### What Requires Lovable Deployment (TanStack Start)

⚠️ After editing, provide Lovable prompt:

| Change Type | Lovable Prompt |
|-------------|----------------|
| Supabase Edge Function code | `"Deploy the [name] edge function"` |
| All Supabase Edge Functions | `"Deploy all edge functions"` |
| New migration file already in the repo | Minimal apply prompt in [migration-tracking.md](references/migration-tracking.md) (do not ask Lovable to design the schema) |
| New table or other schema change | Prepare the SQL locally in the tracked folder, sync, then the same apply prompt |
| RLS policy | `"Enable RLS on [table] allowing [who] to [what]"` |
| Storage bucket | `"Create a [public/private] bucket called [name]"` |
| Secret/env var | Manual: Cloud → Secrets → Add |

> **Note:** TanStack server functions (`createServerFn`) are **not** Supabase Edge Functions. They live in `app/` and deploy automatically via GitHub sync — no Lovable prompt needed. Only `supabase/functions/` requires manual deployment.

### TanStack Start File Structure

```
project/
├── app/                          # ✅ Safe - auto-syncs
│   ├── routes/                   # File-based routing
│   │   ├── __root.tsx            # Root layout
│   │   ├── index.tsx             # Home page (/)
│   │   └── [route].tsx           # Other pages
│   ├── components/               # Shared UI components
│   ├── lib/                      # Utilities and helpers
│   └── *.server.ts               # ✅ Server functions (auto-deploy)
├── app.config.ts                 # TanStack Start config
├── public/                       # Static assets
├── supabase/
│   ├── functions/                # ✅ Edit code, ⚠️ needs deploy
│   └── migrations/               # legacy files only if this project has no Drizzle journal
└── CLAUDE.md                     # Project context
```

---

## Core Concept (Both Architectures)

Lovable uses **two-way GitHub sync** on the `main` branch only:
- Frontend and server-side code (including TanStack server functions) sync automatically
- Supabase Edge Functions and database migrations require a Lovable apply/deploy prompt after
  the code is synced; prepare the files locally first (see [migration-tracking.md](references/migration-tracking.md))

## Drafts (Parallel Versions)

Lovable **drafts** are hosted, branch-like copies of a project with their own chat, preview, and
edits. Nothing in a draft reaches the project until it is **accepted**, and accepting does not
publish. Key facts for local agents:

- Drafts **do not sync with Git**: they never appear as repository branches, and their code reaches
  GitHub `main` only after acceptance. Pull `main` after a draft is accepted.
- Use drafts only for hosted work the user wants to review first; keep local edits on `main` as usual.
- Edge-function deployment, secrets, sign-in methods, storage settings, payments, email, enabling AI,
  and enabling the built-in backend happen from the main version only.
- Draft schema changes are additive and are applied to the project database on accept.
- Check `backend_kind` before writing data in a draft preview; unless a draft backend is clearly
  isolated, draft writes hit the real database and are not undone by deleting the draft.
- Accepting a draft requires the user's explicit acceptance, even with YOLO on.

Full procedure: [`references/drafts.md`](references/drafts.md) and the `lovable-drafts` skill.

## Repository Instruction Files Are Read by Lovable

Lovable's hosted agent reads top-level `AGENTS.md` and `CLAUDE.md` with every message (and
subfolder `AGENTS.md` files when working in those folders), and on paid plans may rewrite outdated
`AGENTS.md` rules. Keep local-agent rules inside the managed, explicitly scoped section and check
synced diffs for hosted edits to it. See
[`references/instruction-boundaries.md`](references/instruction-boundaries.md).

## Response Format

When backend deployment is needed, always output:

```
📋 **LOVABLE PROMPT:**
> "[exact prompt to copy-paste]"
```

For destructive operations, add:
```
⚠️ **Warning**: [explanation of risk]
```

## File Structure Reference

### Vite SPA (Legacy — `vite.config.ts` present)

```
project/
├── src/                          # ✅ Safe - auto-syncs
│   ├── components/
│   ├── pages/
│   ├── hooks/
│   ├── lib/
│   └── integrations/supabase/
│       ├── client.ts             # ⚠️ Has Supabase URLs
│       └── types.ts
├── supabase/
│   ├── functions/                # ✅ Edit code, ⚠️ needs deploy
│   │   └── [function-name]/
│   │       └── index.ts
│   ├── migrations/               # earlier setup only (or historical files if moved to Drizzle)
│   │   └── YYYYMMDDHHMMSS_*.sql
│   └── config.toml               # ⚠️ Lovable Cloud manages
├── .env                          # Local only - Lovable ignores
└── CLAUDE.md                     # Project context
```

### TanStack Start (New — `app.config.ts` present)

```
project/
├── app/                          # ✅ Safe - auto-syncs
│   ├── routes/                   # File-based routing
│   │   ├── __root.tsx            # Root layout
│   │   ├── index.tsx             # Home route (/)
│   │   └── [name].tsx            # Named routes
│   ├── components/               # Shared components
│   ├── lib/                      # Utilities
│   ├── integrations/supabase/    # Supabase client + types
│   └── *.server.ts               # ✅ Server functions (auto-deploy, no prompt needed)
├── app.config.ts                 # TanStack Start config
├── public/                       # Static assets
├── supabase/
│   ├── functions/                # ✅ Edit code, ⚠️ needs deploy via Lovable
│   │   └── [function-name]/
│   │       └── index.ts
│   ├── migrations/               # earlier setup only (or historical files if moved to Drizzle)
│   │   └── YYYYMMDDHHMMSS_*.sql
│   └── config.toml               # ⚠️ Lovable Cloud manages
├── .env                          # Local only - Lovable ignores
└── CLAUDE.md                     # Project context
```

## Backend Types

### Lovable Cloud
- Backend managed entirely by Lovable
- No Supabase dashboard access
- All operations via Lovable prompts
- Secrets in Cloud → Secrets UI
- One database per project: the Test and Live environments were retired on October 23, 2026 and
  replaced by drafts (detached Test databases are deleted on December 1, 2026)
- Schema changes are recorded as Drizzle migration files under `drizzle/migrations/`, listed
  in `drizzle/migrations/meta/_journal.json`. Prefer adding new files locally with a journal
  entry (ideally via `drizzle-kit`) and asking Lovable only to apply them. Do not hand-edit
  `drizzle.config.ts` or `drizzle/schema.ts`. A SQL file without a journal entry is ignored.
  Full rules: [migration-tracking.md](references/migration-tracking.md).
- Database tools live under More → Database (SQL editor, Edge functions, Jobs). Never use the
  SQL editor or `query_database` to apply schema changes.

### Own Supabase
- Direct Supabase dashboard access
- Can use Supabase CLI: `supabase functions deploy`
- More flexibility but manual setup

## Quick Prompts Reference

### Edge Functions
```
"Deploy all edge functions"
"Deploy the send-email edge function"
"Create an edge function called [name] that [description]"
"Show logs for [name] edge function"
"The [name] edge function returns [error]. Fix it"
```

### Database
```
"Apply only these already-synced pending Drizzle migrations: [tags]. Do not inspect, refactor, test, or edit unrelated files. Refresh generated types if needed."
```
Prepare the SQL locally first (see [migration-tracking.md](references/migration-tracking.md)). Do not start with an open-ended “create a table…” prompt.

### RLS Policies
```
"Enable RLS on [table]"
"Add RLS policy on [table] allowing authenticated users to read all rows"
"Add RLS policy on [table] allowing users to only access their own rows"
```

### Storage
```
"Create a public storage bucket called [name]"
"Create a private storage bucket called [name]"
"Allow authenticated users to upload to [bucket]"
```

### Auth
```
"Enable Google authentication"
"Enable GitHub authentication"
"When user signs up, create row in profiles table"
```

## Branch Rules

- **Only `main` syncs** with Lovable
- Feature branches don't deploy until merged
- Lovable syncs within 1-2 minutes of push
- Lovable drafts are **not** Git branches and do not sync; accepted drafts arrive on `main` as a
  normal commit

## Yolo Mode - Automated Deployments (Beta)

When `yolo_mode: on` in CLAUDE.md, deployments are automated via browser automation:

### How It Works

Instead of showing manual prompts, the **yolo skill** (`/skills/yolo/SKILL.md`) takes over:
1. Automatically navigates to Lovable.dev
2. Submits deployment prompts
3. Monitors for success/failure
4. Runs verification tests (if enabled)
5. Reports deployment summary

### When Yolo Mode Activates

- During `/lovable:deploy-edge` command
- During `/lovable:apply-migration` command
- When `yolo_mode: on` in CLAUDE.md

### Configure Yolo Mode

```
/lovable:yolo on               # Enable with testing
/lovable:yolo on --no-testing  # Enable without testing
/lovable:yolo on --debug       # Enable with verbose logs
/lovable:yolo off              # Disable
```

### Beta Status

⚠️ Yolo mode is in beta:
- Requires Claude in Chrome extension
- May have bugs or UI compatibility issues
- Always has manual fallback
- See `/skills/yolo/SKILL.md` for details

## Debugging Checklist

1. **Frontend not updating?**
   - On `main` branch?
   - Changes pushed?
   - Wait 1-2 min

2. **Edge Function not working?**
   - Deployed via Lovable (or yolo mode)?
   - Secrets set in Cloud UI?
   - Check logs in Lovable

3. **Database query failing?**
   - Migration applied (via Lovable or yolo mode)?
   - RLS policies correct?
   - Table exists?

4. **Draft change missing locally?**
   - Drafts don't sync to Git; was the draft accepted?
   - After acceptance, pull `main`

5. **Yolo mode not working?**
   - Check `yolo_mode: on` in CLAUDE.md
   - Chrome extension installed?
   - Logged into Lovable?
   - See yolo skill for troubleshooting
