import {readFileSync,readdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const base=new URL('../workflows/',import.meta.url);
const namesOnDisk = readdirSync(base).filter(f=>f.endsWith('.json'));
assert.equal(namesOnDisk.length,8);
const files = [...namesOnDisk, '../osm/0-places.json'];
for (const file of files) {
 const w=JSON.parse(readFileSync(new URL(file,base),'utf8'));
 if (file.startsWith('../osm/')) {
  const search=w.nodes.find(n=>n.name==='Search OpenStreetMap');
  assert.equal(search.type,'n8n-nodes-base.postgres');
  assert(search.parameters.query.includes('outreach_osm.poi'));
  assert(!JSON.stringify(w).includes('places.googleapis.com'));
  assert(w.nodes.find(n=>n.name==='Prepare row').parameters.jsCode.includes("approved:'NO'"));
 }
 assert.equal(w.active,false);
 const names=new Set(w.nodes.map(n=>n.name));
 assert.equal(names.size,w.nodes.length);
 for(const [from,c] of Object.entries(w.connections)){
  assert(names.has(from));
  for(const edge of c.main.flat())assert(names.has(edge.node));
 }
 for(const n of w.nodes){
  assert(!n.credentials);
  if(n.parameters.jsCode)new Function(n.parameters.jsCode);
  if(n.type.endsWith('googleSheets')){
   assert.equal(n.parameters.documentId.value,'YOUR_SPREADSHEET_ID');
   assert.equal(n.parameters.sheetName.mode,'name');
  }
  if(n.type.endsWith('.gmail'))assert(!['send','reply'].includes(n.parameters.operation));
  if(file.startsWith('A-'))assert(!JSON.stringify(n).includes('api.brevo.com'));
 }
 console.log(file,w.nodes.length,'nodes OK');
}

const appendHeaders = {"Activity": ["timestamp_utc", "lead_id", "email", "event", "stage", "detail"], "Leads": ["lead_id", "created_on", "name", "company", "role", "email", "phone", "linkedin", "country", "source", "segment", "priority", "context", "permission_basis", "approved", "suppressed", "status", "stage", "subject", "next_due_at", "last_sent_at", "draft_id", "thread_id", "message_id", "reply_category", "notes"], "Suppression": ["email_or_domain", "reason", "added_on", "added_by", "notes"]};
for (const f of files) {
 const w=JSON.parse(readFileSync(new URL(f,base),'utf8'));
 assert(!w.id && !w.pinData && !w.staticData && !w.versionId);
 assert.equal(w.settings.timezone,'UTC');
 for(const n of w.nodes){
  assert(!n.webhookId);
  if(n.parameters.url==='https://integrate.api.nvidia.com/v1/chat/completions'){
   const build=w.nodes.find(x=>x.name===(f.endsWith('0-places.json')?'Read website':'Build request'));
   assert(build.parameters.jsCode.includes('enable_thinking:false'));
  }
  if(n.parameters.operation==='append' && n.type.endsWith('googleSheets')){
   const tab=n.parameters.sheetName.value;
   const fields=appendHeaders[tab];
   assert.deepEqual(n.parameters.columns.schema.map(c=>c.id),fields);
  }
 }
 if(/^(A-|D-)/.test(f)){
  const claim=w.nodes.find(n=>n.name==='Claim');
  assert(claim.alwaysOutputData && claim.parameters.query.includes('public.outreach_claim'));
  assert(claim.parameters.options.queryReplacement.includes('$now.zoneName'));
  assert.equal(w.connections.Claim.main[0][0].node,'Claimed');
  assert.equal(w.connections.Claimed.main[1][0].node,'Loop Over Items');
 }
}
console.log('Portable defaults, headers and claim gates OK');
