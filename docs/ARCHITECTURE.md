# 架构说明

## 三层事实模型

1. raw layer：可重放的 API 原始返回，按日期保存。raw 可能包含敏感信息，不进入 Git。
2. daily layer：每日事实源 JSON。API 字段和手动字段合并在这里。
3. view layer：Obsidian Markdown 看板、每日笔记、周复盘，均可由 daily layer 再生成。

## 字段所有权

API owned fields：
- `activity.steps`
- `activity.active_minutes`
- `activity.total_calories`
- `activity.resting_hr`
- `activity.logged_activities`
- `sleep.*`

Manual owned fields：
- `body.weight_kg`, `body.body_fat_pct`, `body.skeletal_muscle_kg`
- `meals.*`
- `water.entries`, `water.total_ml`
- `notes`

同步器只能覆盖 API owned fields；手动字段必须 merge 保留。

## 分析层

周复盘默认只读 daily JSON，输出：
- 7 天均重、体脂、肌肉量
- 步数/饮水/睡眠达标天数
- 力量训练次数
- S+/S/A 饮食占比
- 数据缺口提醒
- 下周建议
