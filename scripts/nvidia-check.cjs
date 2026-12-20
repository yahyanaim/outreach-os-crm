require('reflect-metadata')
require('./dist/config')
const {Container}=require('@n8n/di')
const {Execute}=require('./dist/commands/execute')
const {WorkflowRunner}=require('./dist/workflow-runner')
const {WorkflowRepository}=require('@n8n/db')
const {createRunExecutionData}=require('n8n-workflow')
const {OwnershipService}=require('./dist/services/ownership.service')
const {ActiveExecutions}=require('./dist/active-executions')
async function run(){
const cmd=new Execute()
cmd.needsTaskRunner=false
await cmd.moduleRegistry.loadModules()
await cmd.init()
if(!process.env.NVIDIA_A_ID)throw Error('Set NVIDIA_A_ID')
const w=await Container.get(WorkflowRepository).findOneBy({id:process.env.NVIDIA_A_ID})
const user=await Container.get(OwnershipService).getInstanceOwner()
const n=name=>w.nodes.find(n=>n.name===name)
const http=n('Write draft')
if(w.active||http.parameters.url!=='https://integrate.api.nvidia.com/v1/chat/completions'||http.credentials.httpHeaderAuth.name!=='Outreach NVIDIA')throw Error()
const cfg=[["send_mode","GMAIL_DRAFT"],["product_name","Outreach OS CRM"],["product_pitch","helps teams manage follow-ups and review email drafts in one CRM"],["language","English"],["daily_cap","1"],["model_id","nvidia/nemotron-3.5-lightning-30b-a3b"]]
cfg.push(['sender_name','Outreach OS CRM'])
const step=Object.fromEntries(['stage','send_after_days','name','goal','instructions','max_words'].map((k,i)=>[k,["0","0","Introduction","Introduce yourself and give one concrete reason this lead might care, based on the context.","Do not list features. End with one easy question.","110"][i]]))
const lead={name:'',company:'Outreach OS CRM',role:'Project owner',context:'Reviewing how follow-up drafts are managed in Outreach OS CRM. Ask if it is clear which Gmail drafts need review and when a follow-up is due.',stage:0}
let input={'Read config':cfg.map(([key,value])=>({key,value})),'Read sequence':[step],'Loop Over Items':[lead]}
const $=k=>({all:()=>input[k].map(json=>({json})),item:{json:input[k][0]}})
const code=(name,j)=>new Function('$','$json',n(name).parameters.jsCode)($,j).json
const built=code('Build request',{})
input['Build request']=[built]

if(built.request.chat_template_kwargs?.enable_thinking!==false)throw Error('config')
w.connections={...w.connections}
delete w.connections[http.name]
const executionData=createRunExecutionData({startData:{destinationNode:{nodeName:http.name,mode:'inclusive'},runNodeFilter:[http.name]},executionData:{nodeExecutionStack:[{node:http,data:{main:[[{json:built}]]},source:null}],waitingExecution:{},waitingExecutionSource:{}},resultData:{runData:{}}})
const id=await Container.get(WorkflowRunner).run({executionMode:'cli',workflowData:w,executionData,userId:user.id})
const res=await Container.get(ActiveExecutions).getPostExecutePromise(id)
const rd=res.data.resultData
console.log('Execution',id,res.status,Object.keys(rd.runData))
if(rd.error){console.log(rd.error.name,rd.error.httpCode,rd.error.message?.replace(/[A-Za-z0-9_-]{25,}/g,'...').slice(0,140));throw Error()}
const result=rd.runData[http.name][0].data.main[0][0].json
const item=code('Validate',result)
console.log(JSON.stringify({model:result.model,subject:item.subject,body:item.body,tokens:result.usage?.total_tokens}))
}
run().then(()=>process.exit(0)).catch(e=>{console.error(e.name,e.stack?.split('\n').slice(0,5).map(x=>x.slice(0,130)));process.exit(1)})
