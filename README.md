# Personal Health Data Agent Blueprint

一个可公开的个人健康数据自动化方案蓝图，抽象自本地 Fitbit → daily JSON → Obsidian 看板 → 周复盘/分析 工作流。

本仓库只包含工具、模板、schema、Skill 和文档，不包含任何个人健康数据、原始 Fitbit 导出、OAuth token、真实体重/饮食/睡眠记录或私有路径。

## 能做什么

- Fitbit 数据拉取：活动、步数、消耗、静息心率、睡眠、训练记录。
- Daily JSON 事实源：把 API 数据和手动记录合并到每天一个结构化 JSON。
- 手动字段保护：饮食、饮水、体重/体脂、备注不会被 Fitbit 同步覆盖。
- Obsidian 看板：从 daily JSON 生成每日 Markdown 和总览看板。
- 趋势分析：生成周复盘，关注 7/14 天体重、步数、饮水、睡眠、力量训练和饮食评级趋势。
- Agent Skill 化：提供一个可安装/复制到 Agent 技能系统的健康数据维护 Skill。
- GitHub 安全边界：默认 .gitignore 排除 data、raw、tokens、backups、Obsidian 私有缓存。

## 项目结构

```text
.
├── config/project.example.json          # 非敏感配置模板
├── docs/                                # 架构、隐私、Fitbit 设置说明
├── schemas/daily.schema.json            # daily JSON schema
├── scripts/
│   ├── fitbit-cli                       # 拉取 Fitbit raw JSON
│   ├── fitbit-core.sh                   # Fitbit token 刷新/请求逻辑
│   ├── fitbit-sync-daily.py             # raw JSON → daily JSON，保护手动字段
│   ├── sync-obsidian.js                 # daily JSON → Obsidian Markdown/看板
│   ├── generate-weekly-review.py        # 周复盘分析
│   └── validate-public-package.py       # 发布前隐私扫描/脚本校验
├── skills/health-data-agent/SKILL.md    # Agent Skill
└── templates/                           # 示例 daily JSON 和 Obsidian 模板
```

## 快速开始

```bash
cp config/project.example.json config/project.json
# 编辑 config/project.json，填入你的本地 data/vault 路径。不要提交这个文件。

# Fitbit OAuth token 建议放在本机私有位置，例如：
# ~/.config/health-data-agent/fitbit.json
# 参考 docs/FITBIT_SETUP.md

# 拉取今天 Fitbit raw 数据
bash scripts/fitbit-cli today --config config/project.json

# 合并到 daily JSON
python3 scripts/fitbit-sync-daily.py today --config config/project.json

# 生成 Obsidian 看板和每日 Markdown
node scripts/sync-obsidian.js --config config/project.json

# 生成上周复盘
python3 scripts/generate-weekly-review.py --config config/project.json --mode previous
```

## 数据流

```text
Fitbit API
  ↓ scripts/fitbit-cli
raw/<YYYY-MM-DD>.json
  ↓ scripts/fitbit-sync-daily.py   # 只更新 API owned fields
health-data/daily/<YYYY-MM-DD>.json
  ↓ scripts/sync-obsidian.js
Obsidian daily logs + dashboard
  ↓ scripts/generate-weekly-review.py
weekly-reviews/<YYYY-Www>.md
```

## 隐私原则

- raw Fitbit JSON、daily JSON、Obsidian 生成结果默认不提交。
- GitHub 仓库只放代码、schema、模板和说明。
- token、client_secret、真实 user_id 只放本机私有配置。
- 示例数据使用虚构日期和虚构数值。

详见 `docs/PRIVACY.md`。
