#!/usr/bin/env node
const {spawnSync}=require('node:child_process');
const {readdirSync}=require('node:fs');
const {join}=require('node:path');
const [command,...args]=process.argv.slice(2);
function run(app,options){
 const p=spawnSync(app,options,{stdio:'inherit',cwd:__dirname});
 if(p.error)console.error(p.error.message);
 process.exitCode=p.status??1;
}
switch(command){
 case 'list': console.log(readdirSync(join(__dirname,'workflows')).filter(x=>x.endsWith('.json')).join('\n'));break;
 case 'check':run(process.execPath,['scripts/check.mjs']);break;
 case 'setup':run('python3',['scripts/configure.py',...args]);break;
 default:
 console.log('Outreach OS CRM\n  npm start -- list\n  npm start -- setup <sheet-url> [--model qwen3:8b] [--discovery places|osm]\n  npm test\n\nImport build/ files in n8n. Start with A local + B. D sends real mail.');
 if(command && command!=='--help')process.exitCode=2;
}
