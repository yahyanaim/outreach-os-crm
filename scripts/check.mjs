import {readFileSync,readdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const base=new URL('../workflows/',import.meta.url);
for (const file of readdirSync(base).filter(f=>f.endsWith('.json'))) {
 const w=JSON.parse(readFileSync(new URL(file,base),'utf8'));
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
  if(n.type.endsWith('googleSheets'))assert.equal(n.parameters.documentId.value,'YOUR_SPREADSHEET_ID');
  if(n.type.endsWith('.gmail'))assert(!['send','reply'].includes(n.parameters.operation));
  if(file.startsWith('A-'))assert(!JSON.stringify(n).includes('api.brevo.com'));
 }
 console.log(file,w.nodes.length,'nodes OK');
}
