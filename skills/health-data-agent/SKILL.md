---
name: health-data-agent
description: Maintain a privacy-preserving Fitbit → daily JSON → Obsidian dashboard → weekly review personal health data pipeline.
version: 1.0.0
tags: [health, fitbit, obsidian, quantified-self, dashboard]
---

# Health Data Agent Skill

Use this skill when maintaining a personal health tracking repository with wearable data, manual meal/water/body records, Obsidian dashboards, and weekly analysis.

## Core rules

1. Treat daily JSON as the source of truth.
2. Treat raw API exports and Obsidian Markdown as regenerable layers.
3. Preserve manual fields when syncing Fitbit data:
   - body measurements
   - meals and ratings
   - water entries
   - notes
4. Never print or commit tokens, Fitbit raw data, or real health records.
5. Before script changes or batch regeneration, create a backup.

## Standard sync

```bash
bash scripts/fitbit-cli today --config config/project.json
python3 scripts/fitbit-sync-daily.py today --config config/project.json
node scripts/sync-obsidian.js --config config/project.json
python3 scripts/generate-weekly-review.py --config config/project.json --mode current
```

## Verification

- latest raw JSON exists for the target date
- daily JSON has `activity.steps`, `activity.total_calories`, `sleep.duration_min`
- manual `body`, `meals`, `water`, `notes` fields are still present
- Obsidian dashboard row matches daily JSON
- weekly review is generated from daily JSON, not hand-written guesses

## Meal rating scale

Use `S+`, `S`, `A`, `B`, `C` for food quality ratings.

## GitHub publishing boundary

Only publish this package's scripts, schema, templates, docs, and skill. Do not publish `data/`, `raw/`, `daily/`, `daily-logs/`, `weekly-reviews/`, `.backup/`, `.mirror/`, or token files.
