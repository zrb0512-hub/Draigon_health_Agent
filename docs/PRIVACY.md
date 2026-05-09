# 隐私与发布边界

## 可以公开

- 脚本源码
- JSON schema
- 示例配置（不含真实 token/path/user_id）
- 虚构示例数据
- Agent Skill 文档
- 运行说明

## 不应公开

- Fitbit raw JSON
- daily JSON 真实记录
- Obsidian 真实看板/每日笔记/周报
- OAuth access_token / refresh_token
- client_secret
- 真实 user_id、邮箱、姓名、体重、饮食、睡眠等个人信息
- 本机私有路径

## 发布前检查

运行：

```bash
python3 scripts/validate-public-package.py .
```

该脚本会检查常见 secret pattern、真实数据目录、未忽略的 token 文件、硬编码家目录路径等。
