#!/usr/bin/env python3
import re, sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
patterns=[
  ('secret keyword', re.compile(r'(?i)(access_token|refresh_token|client_secret)\s*[:=]\s*["\']?(?!YOUR_|<|\{)[A-Za-z0-9_\-.]{12,}')),
  ('private home path', re.compile(r'/home/[A-Za-z0-9_.-]+/')),
  ('raw date record', re.compile(r'(^|/)20\d{2}-\d{2}-\d{2}\.(json|md)$')),
]
skip={'.git','node_modules','__pycache__'}
errors=[]
for p in root.rglob('*'):
    if any(part in skip for part in p.parts) or not p.is_file(): continue
    rel=p.relative_to(root).as_posix()
    text=p.read_text(errors='ignore')
    for name,pat in patterns:
        if pat.search(text): errors.append(f'{name}: {rel}')
    if rel.startswith(('data/','raw/','daily/','health-data/','daily-logs/','weekly-reviews/')):
        errors.append(f'personal data path should not be in package: {rel}')
if errors:
    print('PUBLIC PACKAGE CHECK FAILED')
    for e in sorted(set(errors)): print('-', e)
    sys.exit(1)
print('PUBLIC PACKAGE CHECK OK')
