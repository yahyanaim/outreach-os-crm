"""Prepare local imports. Never store credentials or spreadsheet IDs in Git."""
import argparse,json,re,secrets,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('sheet',help='Google Sheets URL or ID')
parser.add_argument('--model',default='qwen3:8b')
args=parser.parse_args()
sid=args.sheet.split('/d/')[-1].split('/')[0].split('?')[0]
if not re.fullmatch('[A-Za-z0-9_-]{20,}',sid):parser.error('Invalid spreadsheet ID')
os.umask(0o077)
env=root/'.env'
if not env.exists():
 with env.open('x') as f:
  for name in ['PG_PASSWORD','N8N_KEY']:print(name+'='+secrets.token_hex(32),file=f)
build=root/'build'
build.mkdir(exist_ok=True)
for src in (root/'workflows').glob('*.json'):
 w=json.loads(src.read_text())
 for n in w['nodes']:
  p=n['parameters']
  if n['type'].endswith('googleSheets'):p['documentId']['value']=sid
  if p.get('url','').endswith(':11434/api/chat'):
   p['jsonBody']=p['jsonBody'].replace("'qwen3:8b'",json.dumps(args.model))
 (build/src.name).write_text(json.dumps(w,indent=2,ensure_ascii=False))
print('Local files ready in build/. Import only the workflows you need.')
