# Fitbit 设置说明

## 1. 创建 Fitbit 应用

在 Fitbit developer portal 创建应用，获得：

- client_id
- client_secret
- redirect_uri

需要的 scope 通常包括：

- activity
- heartrate
- sleep
- profile

## 2. 私有 token 文件

不要把 token 写入 Git 仓库。建议位置：

```text
~/.config/health-data-agent/fitbit.json
```

格式：

```json
{
  "client_id": "YOUR_CLIENT_ID",
  "client_secret": "YOUR_CLIENT_SECRET",
  "access_token": "YOUR_ACCESS_TOKEN",
  "refresh_token": "YOUR_REFRESH_TOKEN",
  "user_id": "-",
  "token_expires_at": 0
}
```

## 3. 拉取数据

```bash
bash scripts/fitbit-cli today --config config/project.json
bash scripts/fitbit-cli yesterday --config config/project.json
bash scripts/fitbit-cli 2026-01-01 --config config/project.json
```

脚本会先验证 token；失效时使用 refresh_token 刷新，然后重试。
