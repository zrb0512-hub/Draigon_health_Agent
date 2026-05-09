#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_CONFIG="config/project.json"
TOKEN_FILE=""
RAW_DIR=""
USER_ID="-"
API_BASE="https://api.fitbit.com/1/user"
TOKEN_URL="https://api.fitbit.com/oauth2/token"

usage_common() {
  echo "Usage: $0 [today|yesterday|YYYY-MM-DD] --config config/project.json" >&2
}

parse_date() {
  case "$1" in
    today) date +%Y-%m-%d ;;
    yesterday) date -d 'yesterday' +%Y-%m-%d ;;
    *) echo "$1" ;;
  esac
}

expand_path() {
  local p="$1"
  if [[ "$p" == ~/* ]]; then echo "${HOME}/${p#~/}"; else echo "$p"; fi
}

load_project_config() {
  PROJECT_CONFIG="$1"
  RAW_DIR=$(jq -r '.paths.raw_dir' "$PROJECT_CONFIG")
  TOKEN_FILE=$(jq -r '.fitbit.token_file' "$PROJECT_CONFIG")
  USER_ID=$(jq -r '.fitbit.user_id // "-"' "$PROJECT_CONFIG")
  RAW_DIR=$(expand_path "$RAW_DIR")
  TOKEN_FILE=$(expand_path "$TOKEN_FILE")
}

read_token_cfg() {
  jq -r "$1" "$TOKEN_FILE"
}

check_token() {
  local token response
  token=$(read_token_cfg '.access_token')
  response=$(curl -sS -H "Authorization: Bearer $token" "${API_BASE}/${USER_ID}/profile.json" || true)
  echo "$response" | jq -e '.user' >/dev/null 2>&1
}

refresh_token() {
  TOKEN_FILE="$TOKEN_FILE" python3 - <<'PY'
import base64, json, os, time, urllib.parse, urllib.request
p=os.environ['TOKEN_FILE']
cfg=json.load(open(p))
data=urllib.parse.urlencode({'grant_type':'refresh_token','refresh_token':cfg['refresh_token']}).encode()
creds=base64.b64encode(f"{cfg['client_id']}:{cfg['client_secret']}".encode()).decode()
req=urllib.request.Request('https://api.fitbit.com/oauth2/token', data=data, headers={
  'Content-Type':'application/x-www-form-urlencoded',
  'Authorization': f'Basic {creds}'
})
with urllib.request.urlopen(req, timeout=20) as resp:
    result=json.loads(resp.read())
cfg['access_token']=result['access_token']
cfg['refresh_token']=result['refresh_token']
cfg['token_expires_at']=int(time.time())+int(result.get('expires_in', 0))
json.dump(cfg, open(p,'w'), indent=2)
print('Token refreshed OK')
PY
}

fetch_fitbit_data() {
  local date="$1" token activities sleep
  token=$(read_token_cfg '.access_token')
  activities=$(curl -sS -H "Authorization: Bearer $token" "${API_BASE}/${USER_ID}/activities/date/${date}.json")
  sleep=$(curl -sS -H "Authorization: Bearer $token" "https://api.fitbit.com/1.2/user/${USER_ID}/sleep/date/${date}.json")
  jq -n --arg date "$date" --arg fetchedAt "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --argjson activities "$activities" --argjson sleep "$sleep" '{date:$date,fetchedAt:$fetchedAt,activities:$activities,sleep:$sleep}'
}

save_raw_data() {
  local date="$1" data="$2"
  mkdir -p "$RAW_DIR"
  echo "$data" | jq '.' > "${RAW_DIR}/${date}.json"
  echo "Saved raw Fitbit data: ${RAW_DIR}/${date}.json" >&2
}
