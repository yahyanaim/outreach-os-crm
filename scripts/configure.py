"""Prepare local imports. Never store credentials or spreadsheet IDs in Git."""
import argparse,json,re,secrets,os,uuid
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('sheet',help='Google Sheets URL or ID')
parser.add_argument('--model',default='qwen3:8b')
parser.add_argument('--discovery',choices=['places','osm'],default='places')
args=parser.parse_args()
sid=args.sheet.split('/d/')[-1].split('/')[0].split('?')[0]
if not re.fullmatch('[A-Za-z0-9_-]{20,}',sid):parser.error('Invalid spreadsheet ID')
os.umask(0o077)
env=root/'.env'
saved={}
if env.exists():
 for line in env.read_text().splitlines():
  key,_,value=line.partition('=')
  if key in ('OUTREACH_TZ','OUTREACH_PORT'):saved[key]=value.strip().strip('"').strip("'")
zone=saved.get('OUTREACH_TZ',os.getenv('OUTREACH_TZ') if not env.exists() else None) or 'UTC'
port=saved.get('OUTREACH_PORT',os.getenv('OUTREACH_PORT') if not env.exists() else None) or '5682'
if not port.isdigit() or not 1024<=int(port)<=65535:parser.error('Invalid OUTREACH_PORT')
try: ZoneInfo(zone)
except (ValueError,ZoneInfoNotFoundError):parser.error('Invalid IANA time zone or missing zoneinfo database')
if not re.fullmatch(r'[A-Za-z0-9._:/-]+',args.model):parser.error('Invalid model tag')
if not env.exists():
 with env.open('x') as f:
  print('OUTREACH_TZ='+zone,file=f)
  print('OUTREACH_PORT='+port,file=f)
  for name in ['PG_PASSWORD' ,'N8N_KEY']:print(name+'='+secrets.token_hex(32),file=f)
build=root/'build'
build.mkdir(exist_ok=True)
for src in (root/'workflows').glob('*.json'):
 if src.name=='0-places.json' and args.discovery=='osm':src=root/'osm'/src.name
 w=json.loads(src.read_text())
 w['settings']['timezone']=zone
 target=build/src.name
 prior=json.loads(target.read_text()) if target.exists() else {}
 hooks={n['name']:n.get('webhookId') for n in prior.get('nodes',[])}
 for n in w['nodes']:
  p=n['parameters']
  if n['type'].endswith('formTrigger'):n['webhookId']=hooks.get(n['name']) or str(uuid.uuid4())
  if n['type'].endswith('httpRequest') and p.get('url','').startswith('https://sheets.googleapis.com/v4/spreadsheets/'):
   p['url']=p['url'].replace('YOUR_SPREADSHEET_ID',sid)
  if n['type'].endswith('googleSheets'):p['documentId']['value']=sid
  if p.get('url','').endswith(':11434/api/chat'):
   p['jsonBody']=p['jsonBody'].replace("'qwen3:8b'",json.dumps(args.model))
 (build/src.name).write_text(json.dumps(w,indent=2,ensure_ascii=False))
print('Local files ready in build/. Import only the workflows you need.')
