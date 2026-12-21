"""Exercise the exact three Claim queries on a disposable, network-isolated PostgreSQL 16."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json, subprocess, time, uuid
root=Path(__file__).resolve().parents[1]
name='outreach-cap-'+uuid.uuid4().hex[:12]
def docker(*args, data=''):
    return subprocess.run(['docker',*args],input=data,text=True,stdout=subprocess.PIPE,check=True,timeout=90).stdout.strip()
def sql(stmt):
    return docker('exec','-i',name,'psql','-X','-U','postgres','-qAt','-v','ON_ERROR_STOP=1',data=stmt)
queries=[]
for f in ('A-local-gmail-drafts','A-nvidia-gmail-drafts','D-brevo-auto'):
    nodes=json.loads((root/'workflows'/(f+'.json')).read_text())['nodes']
    n=next(n for n in nodes if n['name']=='Claim')
    assert n.get('alwaysOutputData') and '$now.zoneName' in n['parameters']['options']['queryReplacement']
    assert 'outreach_claim' in n['parameters']['query']
    queries.append(n['parameters']['query'])
def claim(i,cap,key):
    return sql(f"""BEGIN ISOLATION LEVEL READ COMMITTED;
    PREPARE take AS {queries[i%3]};
    EXECUTE take('{key}',0,'{key}@example.invalid',{cap},'Africa/Casablanca');
    SELECT pg_sleep(0.12);
    COMMIT;""")
def race(cap,expected,same=False,existing=0):
    with ThreadPoolExecutor(max_workers=12) as pool:
        out=list(pool.map(lambda i:claim(i,cap,'same' if same else f'lead{i}'),range(12)))
    wins=sum(bool(v) for v in out)
    count=int(sql("SELECT count(*) FROM outreach_events WHERE created_at >= now()-interval '1 hour';"))
    if (wins,count)!=(expected,existing+expected):
        raise RuntimeError((cap,wins,count,out))
    print('12 concurrent sessions, cap',cap,'existing',existing,'same stage and lead',same,'accepted',wins)
docker('run','--rm','-d','--network','none','--name',name,'--tmpfs','/var/lib/postgresql/data','-e','POSTGRES_HOST_AUTH_METHOD=trust','postgres:16-alpine','-c','listen_addresses=')
try:
    for _ in range(60):
        if subprocess.run(['docker','exec',name,'pg_isready','-U','postgres'],stdout=subprocess.DEVNULL).returncode==0:
            time.sleep(1)
            break
        time.sleep(1)
    schema=(root/'db/schema.sql').read_text()
    sql(schema)
    sql(schema)
    race(1,1)
    race(1,0,existing=1)
    sql('TRUNCATE outreach_events;')
    race(10,10)
    sql('TRUNCATE outreach_events;')
    sql("INSERT INTO suppression(email,reason) VALUES('@example.invalid','test domain');")
    assert not claim(0,10,'domain')
    sql('TRUNCATE suppression;')
    race(3,3)
    sql('TRUNCATE outreach_events;')
    race(12,1,True)
    sql("TRUNCATE outreach_events; INSERT INTO suppression(email,reason) VALUES('BLOCK@example.invalid','test');")
    if claim(0,2,'block') or claim(1,0,'disabled'):
        raise RuntimeError('Suppression or zero cap failed')
    sql("INSERT INTO outreach_events(lead_id,stage,email,created_at) VALUES('old',0,'old@example.invalid',now()-interval '2 days');")
    race(1,1)
    print('PASS: cap, deduplication, suppression, prior day, zero cap, schema reapplication')
finally:
    docker('stop','-t','3',name)
