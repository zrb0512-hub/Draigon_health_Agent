# Draigon Health Agent

A privacy-first personal health data agent blueprint for building a Fitbit → daily JSON → Obsidian dashboard → weekly analysis workflow.

This repository is the public, data-free version of a real personal health automation system. It contains only reusable tooling, schemas, templates, docs, and an Agent Skill. It does not contain personal health records, Fitbit raw exports, OAuth tokens, private Obsidian notes, or real body/meal/sleep data.

## What this project provides

- Fitbit sync pipeline
  - Fetch activity, steps, calories, resting heart rate, workouts, and sleep.
  - Validate Fitbit token and refresh it only when needed.
  - Store raw API responses locally outside Git.

- Daily JSON source of truth
  - One structured JSON record per day.
  - Fitbit/API-owned fields are separated from manual fields.
  - Manual body, meals, water, and notes are preserved during API sync.

- Obsidian dashboard generation
  - Generate daily Markdown health logs from daily JSON.
  - Generate a dashboard table and 7-day trend summary.
  - Use Obsidian wikilinks for date-level navigation.

- Weekly review and analysis
  - Calculate 7-day averages for weight, body fat, muscle, steps, sleep, and water.
  - Count strength training sessions.
  - Track meal quality with S+, S, A, B, C ratings.
  - Report missing data and next actions.

- Agent Skill
  - A reusable `health-data-agent` Skill for AI agents maintaining this workflow.
  - Includes sync rules, data safety boundaries, and verification checklist.

- GitHub-safe release boundary
  - `.gitignore` excludes raw data, daily records, generated private dashboards, backups, mirrors, and secrets.
  - CI validates that the public package does not contain obvious secrets or personal data paths.

## Repository layout

```text
.
├── config/
│   └── project.example.json          # Non-secret config template
├── docs/
│   ├── ARCHITECTURE.md               # Data flow and field ownership
│   ├── FITBIT_SETUP.md               # Fitbit token setup notes
│   └── PRIVACY.md                    # What can/cannot be published
├── schemas/
│   └── daily.schema.json             # Daily health record schema
├── scripts/
│   ├── fitbit-cli                    # Fetch Fitbit raw JSON
│   ├── fitbit-core.sh                # Fitbit token/API helpers
│   ├── fitbit-sync-daily.py          # Raw Fitbit JSON → daily JSON
│   ├── sync-obsidian.js              # Daily JSON → Obsidian Markdown/dashboard
│   ├── generate-weekly-review.py     # Weekly trend review
│   └── validate-public-package.py    # Pre-publish privacy check
├── skills/
│   └── health-data-agent/SKILL.md    # AI agent skill
└── templates/
    ├── daily.example.json            # Fictional example only
    └── obsidian-daily-template.md
```

## Data flow

```text
Fitbit API
  ↓ scripts/fitbit-cli
local raw/<YYYY-MM-DD>.json
  ↓ scripts/fitbit-sync-daily.py
local daily/<YYYY-MM-DD>.json
  ↓ scripts/sync-obsidian.js
Obsidian daily logs + dashboard
  ↓ scripts/generate-weekly-review.py
weekly review Markdown
```

The daily JSON layer is the source of truth. Raw Fitbit responses and Obsidian Markdown are regenerable layers.

## Quick start

```bash
cp config/project.example.json config/project.json
```

Edit `config/project.json` for your local paths. Do not commit it.

Create a private Fitbit token file, for example:

```text
~/.config/health-data-agent/fitbit.json
```

See `docs/FITBIT_SETUP.md` for token structure and Fitbit app setup.

Then run:

```bash
# 1. Fetch Fitbit raw data for today
bash scripts/fitbit-cli today --config config/project.json

# 2. Merge Fitbit API fields into daily JSON
python3 scripts/fitbit-sync-daily.py today --config config/project.json

# 3. Generate Obsidian daily notes and dashboard
node scripts/sync-obsidian.js --config config/project.json

# 4. Generate current week review
python3 scripts/generate-weekly-review.py --config config/project.json --mode current
```

## Field ownership model

API-owned fields can be overwritten by sync:

- `activity.steps`
- `activity.active_minutes`
- `activity.total_calories`
- `activity.resting_hr`
- `activity.logged_activities`
- `sleep.*`

Manual-owned fields must be preserved:

- `body.*`
- `meals.*`
- `water.*`
- `notes`

This is the most important safety rule in the project.

## Privacy model

Safe to publish:

- scripts
- docs
- schema
- templates with fictional values
- Agent Skill
- CI validation workflow

Do not publish:

- Fitbit raw JSON
- real daily JSON
- real Obsidian daily logs/dashboard/weekly reviews
- access tokens or refresh tokens
- client secrets
- real user IDs
- real body, meal, sleep, workout, or health notes

Run before publishing:

```bash
python3 scripts/validate-public-package.py .
```

## Validation

Local checks:

```bash
python3 scripts/validate-public-package.py .
python3 -m py_compile scripts/*.py
bash -n scripts/fitbit-cli scripts/fitbit-core.sh
node --check scripts/sync-obsidian.js
```

GitHub Actions runs the same public package validation on push and pull request.

## Using the Agent Skill

Copy or install:

```text
skills/health-data-agent/SKILL.md
```

The Skill teaches an AI agent to:

- keep daily JSON as the source of truth
- preserve manual fields during Fitbit sync
- regenerate Obsidian views from source data
- create weekly reviews from daily records
- avoid leaking personal health data

## License

MIT
