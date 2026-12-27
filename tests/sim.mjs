import fs from 'fs';
const D=new URL('./out_w/', import.meta.url).pathname; const wf=id=>JSON.parse(fs.readFileSync(D+id+'.json'));
function code(w,n,item,named){const js=w.nodes.find(x=>x.name===n).parameters.jsCode;const $=k=>({first:()=>({json:named[k]}),all:()=>[{json:named[k]}],isExecuted:false});
 return new Function('$input','$','$getWorkflowStaticData',js)({first:()=>({json:item})},$,()=>({}))[0].json;}
export function run(body,ai){const m=wf('szCsRetrnMain001');const named={};let o=code(m,'Start + validate',{headers:{},body},named);named['Start + validate']=o;const prompts=[];
 for(const id of ['szCsRetrnRead001','szCsRetrnFact002','szCsRetrnRule003']){const w=wf(id);const nm={};for(const n of w.nodes)if(n.type.endsWith('.code')){
  if(/r = \$input/.test(n.parameters.jsCode)){let a=ai;if(typeof a==='function')a=a(o);o=code(w,n.name,a&&o.use_ai?{model:'mock',choices:[{message:{content:JSON.stringify(a)}}]}:{error:'busy'},nm)}else{o=code(w,n.name,o,nm);nm[n.name]=o;if(o.gbody)prompts.push(o.gbody.messages[0].content)}}}
 const r=code(m,'Render result',o,named);return {r:r.api.result,html:r.html,prompts};}
export const S=JSON.parse(wf('szCsRetrnMain001').nodes.find(n=>n.name==='Serve the web UI').parameters.responseBody.match(/const SAMPLES = (.*);\n/)[1]);
export const show=(t,r)=>{console.log('\n#####',t,r.seconds+'s',r.models,r.fallbacks,'total',r.refund_total,JSON.stringify(r.verify));for(const m of r.messages){console.log('\n['+m.n+'] '+m.language+' '+m.text+(m.cut.length?'  CUT:'+m.cut:''));for(const c of r.cases.filter(c=>c.msg===m.n)){console.log('   =>',c.status.toUpperCase(),c.special,c.order,c.item,'| qty',c.qty,c.reason,c.condition,c.wish,'photo',c.photo,'days',c.days,'|',c.rules.join(','),'| Tk',c.amount,c.sum,'|',c.courier);console.log('      ',c.why);c.checks.forEach(k=>console.log('       !!',k))}console.log('   REPLY',m.reply.replace(/\n+/g,' / '))}r.checks.forEach(c=>console.log(' C',c))};
