#!/usr/bin/env node
const fs = require('fs');
const path = require('path');

function arg(name, fallback) { const i=process.argv.indexOf(name); return i>=0 ? process.argv[i+1] : fallback; }
function readJson(p) { return JSON.parse(fs.readFileSync(p, 'utf8')); }
function ensureDir(p) { fs.mkdirSync(p, {recursive:true}); }
function fmt(v, suffix='') { return (v === null || v === undefined || Number.isNaN(v)) ? '--' : `${v}${suffix}`; }
function rating(m) { return m && (m.rating || m.grade || m.summary) ? `${m.rating || m.grade || '--'} ${m.summary || ''}`.trim() : '--'; }
function avg(vals) { const xs=vals.filter(v=>typeof v==='number'); return xs.length ? xs.reduce((a,b)=>a+b,0)/xs.length : null; }

const cfg = readJson(arg('--config', 'config/project.json'));
const dailyDir = path.resolve(cfg.paths.daily_dir);
const outDir = path.resolve(cfg.paths.obsidian_daily_dir);
const boardPath = path.resolve(cfg.paths.obsidian_dashboard);
ensureDir(outDir); ensureDir(path.dirname(boardPath));

const files = fs.existsSync(dailyDir) ? fs.readdirSync(dailyDir).filter(f=>/^\d{4}-\d{2}-\d{2}\.json$/.test(f)).sort() : [];
const rows=[];
for (const f of files) {
  const d = readJson(path.join(dailyDir, f));
  const a=d.activity||{}, s=d.sleep||{}, w=d.water||{}, b=d.body||{}, meals=d.meals||{};
  const workouts=(a.logged_activities||[]).map(x=>`- ${x.type || 'Workout'} ${fmt(x.duration_min,'min')} ${fmt(x.calories,'kcal')}`).join('\n') || '- --';
  const md = `# ${d.date} Health Log\n\n## Metrics\n\n- Weight: ${fmt(b.weight_kg,'kg')}\n- Body fat: ${fmt(b.body_fat_pct,'%')}\n- Steps: ${fmt(a.steps)}\n- Calories: ${fmt(a.total_calories,'kcal')}\n- Resting HR: ${fmt(a.resting_hr)}\n- Sleep: ${fmt(s.duration_min,'min')}\n- Water: ${fmt(w.total_ml,'ml')}\n\n## Meals\n\n- Breakfast: ${rating(meals.breakfast)}\n- Lunch: ${rating(meals.lunch)}\n- Dinner: ${rating(meals.dinner)}\n\n## Workouts\n\n${workouts}\n\n## Notes\n\n${d.notes || '--'}\n`;
  fs.writeFileSync(path.join(outDir, `${d.date}.md`), md);
  rows.push({date:d.date, weight:b.weight_kg, steps:a.steps, calories:a.total_calories, rhr:a.resting_hr, sleep:s.duration_min, water:w.total_ml});
}
const last7=rows.slice(-7);
const lines=[];
lines.push('# Health Dashboard');
lines.push('');
lines.push('> Generated from daily JSON. Do not edit generated sections manually.');
lines.push('');
lines.push('## 7-day trend');
lines.push('');
lines.push(`- Average weight: ${fmt(avg(last7.map(r=>r.weight))?.toFixed(1),'kg')}`);
lines.push(`- Average steps: ${fmt(Math.round(avg(last7.map(r=>r.steps)) || 0))}`);
lines.push(`- Average sleep: ${fmt(Math.round(avg(last7.map(r=>r.sleep)) || 0),'min')}`);
lines.push(`- Average water: ${fmt(Math.round(avg(last7.map(r=>r.water)) || 0),'ml')}`);
lines.push('');
lines.push('## Daily table');
lines.push('');
lines.push('| Date | Weight | Steps | Calories | RHR | Sleep | Water |');
lines.push('| --- | ---: | ---: | ---: | ---: | ---: | ---: |');
for (const r of rows.slice().reverse()) lines.push(`| [[${r.date}]] | ${fmt(r.weight,'kg')} | ${fmt(r.steps)} | ${fmt(r.calories)} | ${fmt(r.rhr)} | ${fmt(r.sleep,'min')} | ${fmt(r.water,'ml')} |`);
fs.writeFileSync(boardPath, lines.join('\n')+'\n');
console.log(`Generated ${files.length} daily notes and dashboard: ${boardPath}`);
