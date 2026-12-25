const CSRF=document.querySelector('meta[name=csrf]').content;
function toast(m,ok=true){const t=document.getElementById('toast');t.innerHTML=`<div class="alert alert-${ok?'success':'danger'} shadow">${m}</div>`;setTimeout(()=>t.innerHTML='',3500)}
async function api(u,d){const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF':CSRF},body:JSON.stringify(d||{})});const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||'Request failed');return j}
