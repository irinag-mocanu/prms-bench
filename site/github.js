// Connects the page to its GitHub repository: proposals are issues, and the published list comes from data/proposals.json.
{
const list=fetch('data/proposals.json',{cache:'no-cache'}).then(r=>r.ok?r.json():Promise.reject()).then(d=>{const a=document.getElementById('repo');if(a&&/^[\w.-]+\/[\w.-]+$/.test(d.repo))a.href='https://github.com/'+d.repo;return d});
list.catch(()=>{});
const snap=l=>({docs:l.map(([id,v])=>({id,data:()=>v}))});
const db=repo=>({
  issue:m=>{const block='```json\n'+JSON.stringify(m,null,1).replace(/`/g,'\\u0060')+'\n```',body='<!-- prms-bench -->\nPlease keep the block below as it is; the site reads it. Add comments under the issue.\n\n'+block,base='https://github.com/'+repo+'/issues/new?title='+encodeURIComponent('[Model] '+m.name),url=base+'&body='+encodeURIComponent(body);
    return url.length>7000?{long:true,url:base,body}:{url,body}},
  collection:c=>({onSnapshot:(f,bad)=>{list.then(d=>f(snap(d.proposals.map(p=>[p.id,c==='proposals'?{...p.data,who:'@'+p.author,at:p.at,issue:p.url,by:p.by&&'@'+p.by}:{status:p.status,blocked:p.blocked||''}])))).catch(bad||(()=>{}))}})
});
const downloads={save:async({filename,data})=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type:filename.endsWith('.csv')?'text/csv;charset=utf-8':'application/json'}));a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}};
window.benchHost={use:async n=>n==='downloads'?downloads:n==='db'?list.then(d=>/^[\w.-]+\/[\w.-]+$/.test(d.repo)?db(d.repo):null,()=>null):null};
}
