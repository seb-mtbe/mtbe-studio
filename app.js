const $=s=>document.querySelector(s), LS=localStorage;
const cfg=()=>({repo:LS.getItem('repo')||'seb-mtbe/mtbe-studio',tok:LS.getItem('tok')||''});
let D=null,tab='valider';
async function gh(path,opt={}){const c=cfg();if(!c.tok)throw new Error('Jeton GitHub non saisi (Réglages).');
 const r=await fetch('https://api.github.com/repos/'+c.repo+path,{...opt,headers:{Authorization:'Bearer '+c.tok,Accept:'application/vnd.github+json','Content-Type':'application/json'}});
 if(!r.ok)throw new Error('GitHub '+r.status);return r.status===204?null:r.json();}
async function load(){try{D=await (await fetch('data.json?'+Date.now())).json();}catch(e){D={pause:false,videos:[]};}
 try{const c=cfg(); if(c.tok){const f=await gh('/contents/data.json');D=JSON.parse(decodeURIComponent(escape(atob(f.content.replace(/\n/g,'')))));D._sha=f.sha;}}catch(e){}
 const loc=JSON.parse(LS.getItem('loc')||'{}');D.videos.forEach(v=>{if(loc[v.id])Object.assign(v,loc[v.id]);});render();}
async function save(){const loc={};D.videos.forEach(v=>loc[v.id]={statut:v.statut,note:v.note});LS.setItem('loc',JSON.stringify(loc));
 if(cfg().tok){try{const body={...D};delete body._sha;const f=await gh('/contents/data.json');
  await gh('/contents/data.json',{method:'PUT',body:JSON.stringify({message:'Validation depuis le téléphone',sha:f.sha,content:btoa(unescape(encodeURIComponent(JSON.stringify(body,null,1))))})});}catch(e){toast('Enregistré sur le téléphone seulement : '+e.message);}}
 render();}
function toast(t){alert(t);}
function fdate(v){const d=new Date(v.date+'T'+v.heure);return d.toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'})+' à '+v.heure.replace(':',' h ');}
function badge(s){return '<span class="badge '+(s==='validé'?'v':s==='à modifier'?'m':'')+'">'+s+'</span>';}
async function copier(id,net){const v=D.videos.find(x=>x.id===id);try{await navigator.clipboard.writeText(v.legendes[net]);toast('Légende copiée');}catch(e){toast('Copie impossible : sélectionne le texte.');}}
async function publier(id,net){const c=cfg();
 if(D.pause){return toast('Tout est en pause. Réactive dans Réglages.');}
 const v=D.videos.find(x=>x.id===id); if(v.statut!=='validé')return toast('Valide d’abord la vidéo.');
 if(!confirm('Publier pour de vrai sur '+net+' ?'))return;
 try{await gh('/actions/workflows/publier.yml/dispatches',{method:'POST',body:JSON.stringify({ref:'main',inputs:{id:id+'-'+net,essai_a_blanc:'false'}})});toast('Publication lancée sur '+net+'.');}catch(e){toast('Échec : '+e.message);}}
function setS(id,s){const v=D.videos.find(x=>x.id===id);v.statut=s;if(s==='validé')v.note='';save();}
function note(id){const v=D.videos.find(x=>x.id===id);const t=$('#n-'+id).value;v.statut='à modifier';v.note=t;save();}
function card(v,full){return `<section class="card"><h3>${v.titre}${badge(v.statut)}</h3><div class="meta">${fdate(v)}</div>
<video src="${v.video}" controls playsinline preload="metadata"></video>
${full?['instagram','facebook','tiktok'].map(n=>`<div class="leg"><b>${n[0].toUpperCase()+n.slice(1)}</b>\n${v.legendes[n]}</div><div class="row"><button onclick="copier('${v.id}','${n}')">Copier</button>${n==='tiktok'?'<a href="https://www.tiktok.com/creator-center/upload" target="_blank" style="text-decoration:none"><button style="width:100%" class="pri">Ouvrir TikTok</button></a>':`<button class="pri" onclick="publier('${v.id}','${n}')">Publier</button>`}</div>`).join(''):''}
<div class="row"><button class="ok" onclick="setS('${v.id}','validé')">OK</button><button class="ko" onclick="note('${v.id}')">À modifier</button></div>
<textarea id="n-${v.id}" rows="2" placeholder="Ce qu'il faut changer…">${v.note||''}</textarea></section>`;}
function render(){$('#pause').hidden=!D.pause;const el=$('#vue');
 if(tab==='valider'){const l=D.videos.filter(v=>v.statut!=='publié');el.innerHTML=l.length?l.map(v=>card(v,true)).join(''):'<p class="note">Rien à valider pour le moment.</p>';}
 else if(tab==='calendrier'){el.innerHTML=D.videos.slice().sort((a,b)=>a.date.localeCompare(b.date)).map(v=>`<section class="card"><h3>${v.titre}</h3><div class="meta">${fdate(v)} ${badge(v.statut)}</div></section>`).join('')+'<p class="note">Les 5 vidéos du 30/12 au 08/01 sont déjà programmées dans Metricool.</p>';}
 else{const c=cfg();el.innerHTML=`<section class="card"><h3>Réglages</h3>
<label class="note">Dépôt GitHub</label><input id="r" value="${c.repo}">
<label class="note">Jeton GitHub (reste sur ce téléphone, jamais envoyé ailleurs)</label><input id="t" type="password" value="${c.tok}" placeholder="github_pat_…">
<div class="row"><button class="pri" onclick="LS.setItem('repo',$('#r').value.trim());LS.setItem('tok',$('#t').value.trim());load();toast('Enregistré')">Enregistrer</button></div>
<p class="note">Sans jeton, l'appli sert à regarder, valider et copier les légendes.</p></section>
<section class="card"><h3>Tout suspendre</h3><p class="note">Bloque toute publication tant que c'est activé.</p>
<div class="row"><button class="${D.pause?'ok':'ko'}" onclick="togglePause()">${D.pause?'Réactiver':'Suspendre tout'}</button></div></section>`;}
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.t===tab));}
async function togglePause(){D.pause=!D.pause;await save();}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{tab=b.dataset.t;render();scrollTo(0,0);});
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
load();
