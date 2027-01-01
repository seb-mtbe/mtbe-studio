const $=s=>document.querySelector(s), LS=localStorage;
const cfg=()=>({repo:LS.getItem('repo')||'seb-mtbe/mtbe-studio',tok:LS.getItem('tok')||''});
let D=null,ST=null,tab='valider';
async function gh(path,opt={}){const c=cfg();if(!c.tok)throw new Error('Jeton GitHub non saisi (Réglages).');
 const r=await fetch('https://api.github.com/repos/'+c.repo+path,{cache:'no-store',...opt,headers:{Authorization:'Bearer '+c.tok,Accept:'application/vnd.github+json','Content-Type':'application/json'}});
 if(!r.ok)throw new Error('GitHub '+r.status);return r.status===204?null:r.json();}
async function lireD(){const f=await gh('/contents/data.json');return {d:JSON.parse(decodeURIComponent(escape(atob(f.content.replace(/\n/g,''))))),sha:f.sha};}
async function load(){let ok=false;
 if(cfg().tok)try{D=(await lireD()).d;ok=true;LS.removeItem('loc');}catch(e){}
 if(!ok){try{D=await (await fetch('data.json?'+Date.now())).json();}catch(e){D=D||{pause:false,videos:[]};}
  const loc=JSON.parse(LS.getItem('loc')||'{}');D.videos.forEach(v=>{if(loc[v.id]&&loc[v.id].media===media(v))Object.assign(v,loc[v.id]);});}
 try{ST=await (await fetch('stats.json?'+Date.now())).json();}catch(e){ST=null;}
 try{AN=await (await fetch('analyse.json?'+Date.now())).json();}catch(e){AN=null;}
 try{PL=await (await fetch('planning.json?'+Date.now())).json();}catch(e){PL=null;}render();}
const media=v=>v.image||v.video;
// Deux comptes séparés : MTB Explorer (par défaut) et Roue Carrée (perso de seb). Tout ce qui est perso porte compte:'roue-carree'.
const CPT={'mtbe':{nom:'MTB Explorer',ig:'mtbexplorer.fr'},'roue-carree':{nom:'Roue Carrée (perso)',ig:'roue.carree',tk:'mtb.roue.carree'}};
const cptDe=v=>CPT[v.compte||'mtbe']?(v.compte||'mtbe'):'mtbe';
const cptBadge=v=>`<span class="cpt ${cptDe(v)}">${CPT[cptDe(v)].nom}</span>`;
let cpt=LS.getItem('cpt')||'tous';
const duCompte=v=>cpt==='tous'||cptDe(v)===cpt;
function setCpt(c){cpt=c;LS.setItem('cpt',c);render();}
const cptBar=()=>segm([['tous','Tous'],['mtbe','MTB Explorer'],['roue-carree','Roue Carrée']],cpt,'setCpt');
// Applique UN changement sur la dernière version en ligne : n'écrase ni les ajouts de l'agent, ni le journal de publication.
async function modifier(change){
 if(!cfg().tok){change(D);const loc={};D.videos.forEach(v=>loc[v.id]={statut:v.statut,note:v.note,date:v.date,heure:v.heure,media:media(v)});LS.setItem('loc',JSON.stringify(loc));render();toast('Enregistré sur ce téléphone seulement : il manque le jeton (Réglages).');return true;}
 for(let essai=0;;essai++)try{const {d,sha}=await lireD();change(d);
   await gh('/contents/data.json',{method:'PUT',body:JSON.stringify({message:'Validation depuis le téléphone',sha,content:btoa(unescape(encodeURIComponent(JSON.stringify(d,null,1))))})});D=d;render();return true;
  }catch(e){if(essai<3&&/409|422/.test(e.message)){await new Promise(r=>setTimeout(r,700*(essai+1)));continue;}
   toast('Rien n’a été enregistré : '+e.message);await load();return false;}}
// Le changement ne vaut que pour le rendu que seb a sous les yeux.
function modifierV(id,vu,fn){return modifier(d=>{const v=d.videos.find(x=>x.id===id);if(!v||media(v)!==vu)throw new Error('ce rendu a été remplacé par une nouvelle version, regarde-la d’abord.');fn(v);});}
function toast(t){alert(t);}
// Chaque réseau peut avoir son heure de pointe (v.heures) ; v.heure reste l'heure commune par défaut.
const heureDe=(v,n)=>(v.heures||{})[n]||v.heure, hTxt=h=>h.replace(':',' h ').replace(' h 00',' h');
function fheures(v,nets){const l=(nets||Object.keys(v.legendes||{})).map(n=>[heureDe(v,n),n]).sort();return new Set(l.map(x=>x[0])).size>1?l.map(([h,n])=>`${RES[n]} ${hTxt(h)}`).join(', '):hTxt(l.length?l[0][0]:v.heure);}
function fdate(v,n){return new Date(v.date+'T'+v.heure).toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'})+(n?' à '+hTxt(heureDe(v,n)):' · '+fheures(v));}
function badge(s){return '<span class="badge '+(s==='validé'?'v':s==='à modifier'?'m':'')+'">'+s+'</span>';}
async function copier(id,net){const v=D.videos.find(x=>x.id===id);try{await navigator.clipboard.writeText(v.legendes[net]);toast('Légende copiée');}catch(e){toast('Copie impossible : sélectionne le texte.');}}
async function publier(id,net){const c=cfg();
 if(D.pause){return toast('Tout est en pause. Réactive dans Réglages.');}
 const v=D.videos.find(x=>x.id===id); if(v.statut!=='validé')return toast('Valide d’abord la vidéo.');
 if(!confirm('Publier pour de vrai sur '+net+' du compte « '+CPT[cptDe(v)].nom+' » (@'+CPT[cptDe(v)].ig+') ?'))return;
 try{await gh('/actions/workflows/publier.yml/dispatches',{method:'POST',body:JSON.stringify({ref:'main',inputs:{id:id+'-'+net,essai_a_blanc:'false'}})});toast('Publication lancée sur '+net+'.');}catch(e){toast('Échec : '+e.message);}}
const vuDe=id=>media(D.videos.find(x=>x.id===id));
function setS(id,s){modifierV(id,vuDe(id),v=>{v.statut=s;if(s==='validé')v.note='';});}
function note(id){const t=$('#n-'+id).value;modifierV(id,vuDe(id),v=>{v.statut='à modifier';v.note=t;});}
function card(v,full){return `<section class="card"><h3>${esc(v.titre)}${badge(v.statut)}</h3><div class="meta">${cptBadge(v)} @${CPT[cptDe(v)].ig} · ${fdate(v)}</div>
${rendu(media(v))}
${full?['instagram','facebook','tiktok'].filter(n=>n in v.legendes).map(n=>`<div class="leg"><b>${n[0].toUpperCase()+n.slice(1)}</b>\n${esc(v.legendes[n]||'Story : pas de légende.')}</div><div class="row"><button onclick="copier('${v.id}','${n}')">Copier</button>${n==='tiktok'?'':`<button class="pri" onclick="publier('${v.id}','${n}')">Publier</button>`}</div>${n==='tiktok'?tkHTML(v):''}`).join(''):''}
<div class="row"><button class="ok" onclick="${v.statut!=='validé'&&!passe(v)?`pubProgrammer('${v.id}','${media(v)}')`:`setS('${v.id}','validé')`}">OK</button><button class="ko" onclick="note('${v.id}')">À modifier</button></div>
<textarea id="n-${v.id}" rows="2" placeholder="Ce qu'il faut changer…">${esc(v.note||'')}</textarea></section>`;}

let wk=null,sel=null;
const JOURS=['Lun','Mar','Mer','Jeu','Ven','Sam','Dim'],H0=8,H1=23;
function iso(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');}
function lundi(d){const x=new Date(d);x.setHours(0,0,0,0);x.setDate(x.getDate()-((x.getDay()+6)%7));return x;}
function aff(dow,h){const b={8:35,9:45,10:55,11:70,12:90,13:80,14:60,15:55,16:60,17:70,18:85,19:95,20:90,21:70,22:45,23:25}[h];let v=b;if(dow>=5){if(h>=10&&h<=12)v=Math.max(v,85);if(h>=18)v=v-8;}return Math.max(5,Math.min(100,v));}
function calHTML(){
 if(!wk){const fut=D.videos.map(v=>new Date(v.date)).filter(x=>x>=new Date(Date.now()-864e5)).sort((a,b)=>a-b)[0];wk=lundi(fut||new Date());}
 const days=[...Array(7)].map((_,i)=>{const x=new Date(wk);x.setDate(x.getDate()+i);return x;});
 const ev={};const add=(date,h,o)=>{const k=date+'|'+parseInt(h);(ev[k]=ev[k]||[]).push(o);};
 D.videos.filter(v=>v.statut!=='écarté'&&duCompte(v)).forEach(v=>{for(const h of new Set(Object.keys(v.legendes).map(n=>heureDe(v,n))))add(v.date,h,{t:'v',v});});(cpt==='roue-carree'?[]:(D.externes||[])).forEach(e=>add(e.date,e.heure,{t:'x',e}));
 const fmt=x=>x.toLocaleDateString('fr-FR',{day:'numeric',month:'short'});
 let h=`<div class="wkbar"><button onclick="wk.setDate(wk.getDate()-7);render()">‹</button><b>${fmt(days[0])} – ${fmt(days[6])} ${days[6].getFullYear()}</b><button onclick="wk.setDate(wk.getDate()+7);render()">›</button></div>
 <div class="grid"><div class="gh"></div>${days.map((x,i)=>`<div class="gh ${iso(x)===iso(new Date())?'today':''}">${JOURS[i]}<small>${x.getDate()}</small></div>`).join('')}`;
 for(let hr=H0;hr<=H1;hr++){h+=`<div class="hr">${hr}h</div>`;
  days.forEach((x,i)=>{const p=aff(i,hr),k=iso(x)+'|'+hr,items=ev[k]||[];
   h+=`<div class="cell" style="background:rgba(80,140,255,${(p/100*0.55).toFixed(2)})" onclick="slot('${iso(x)}',${hr})"><i>${p}%</i>${items.map(o=>o.t==='v'?`<b class="ev ${o.v.statut==='validé'?'ok':''}" onclick="event.stopPropagation();voir('${o.v.id}')">▶</b>`:`<b class="ev ext" title="${o.e.titre}" onclick="event.stopPropagation();toast('${o.e.titre.replace(/'/g,"’")} · ${o.e.heure}')">M</b>`).join('')}</div>`;});}
 h+=`</div><p class="note">Zones bleues : affluence estimée (${D.affluence?D.affluence.source:'estimation'}). ${D.affluence?D.affluence.note:''}<br>▶ vidéo MTBE Studio · M déjà programmé dans Metricool. Touche une case pour y placer une vidéo.</p>`;
 if(sel)h+=sheet();return h;}
function nav(){history.pushState({tab,sel},'');}
function voir(id){sel={mode:'voir',id};nav();render();}
function slot(date,hr){sel={mode:'place',date,hr};nav();render();}
function fermer(){if(history.state&&history.state.sel)history.back();else{sel=null;render();}}
function placer(id){const {date,hr}=sel;sel=null;modifierV(id,vuDe(id),v=>{v.date=date;v.heure=String(hr).padStart(2,'0')+':30';delete v.heures;});if(history.state&&history.state.sel)history.back();}
function sheet(){if(sel.mode==='voir'){const v=D.videos.find(x=>x.id===sel.id);return `<div class="sheet"><button class="x" onclick="fermer()">Fermer</button>${card(v,false)}</div>`;}
 const l=D.videos.filter(v=>!['publié','écarté'].includes(v.statut));return `<div class="sheet"><button class="x" onclick="fermer()">Fermer</button><h3>${new Date(sel.date).toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'})} à ${sel.hr} h</h3><p class="note">Quelle vidéo placer ici (à ${sel.hr} h 30) ?</p>${l.map(v=>`<button class="pri" style="width:100%;margin:4px 0" onclick="placer('${v.id}')">${esc(v.titre)}</button>`).join('')}</div>`;}

function render(){document.body.dataset.tab=tab;$('#pause').hidden=!D.pause;const el=$('#vue');
 if(tab==='valider'){const l=D.videos.filter(v=>!['publié','écarté'].includes(v.statut)&&duCompte(v));el.innerHTML=cptBar()+(cpt==='roue-carree'?'':plHTML())+(l.length?l.map(v=>card(v,true)).join(''):'<p class="note">Rien d’autre à valider pour le moment.</p>')+ecartesHTML();}
 else if(tab==='tchat'){tchatVue(el);}
 else if(tab==='stats'){el.innerHTML=cptBar()+(cpt==='roue-carree'?'<section class="card"><h3>Roue Carrée (perso)</h3><p class="note">Pas encore de relevé pour ce compte : les statistiques de l’appli (onglets Tout, Instagram, TikTok, Facebook) sont celles de MTB Explorer uniquement et ne sont jamais mélangées avec le perso. Le relevé Roue Carrée sera ajouté quand sa clé Meta sera en place.</p></section>':statsHTML());}
 else if(tab==='calendrier'){el.innerHTML=cptBar()+calHTML();}
 else{const c=cfg();el.innerHTML=`<section class="card"><h3>Réglages</h3>
<label class="note">Dépôt GitHub</label><input id="r" value="${c.repo}">
<label class="note">Jeton GitHub (reste sur ce téléphone, jamais envoyé ailleurs)</label><input id="t" type="password" value="${c.tok}" placeholder="github_pat_…">
<div class="row"><button class="pri" onclick="LS.setItem('repo',$('#r').value.trim());LS.setItem('tok',$('#t').value.trim());load();chargerTchat();toast('Enregistré')">Enregistrer</button></div>
<p class="note">Sans jeton, l'appli sert à regarder, valider et copier les légendes. Le tchat a besoin du jeton : <a href="${JETON_URL}" target="_blank" rel="noopener">le créer</a>.</p></section>
<section class="card"><h3>Tout suspendre</h3><p class="note">Bloque toute publication tant que c'est activé.</p>
<div class="row"><button class="${D.pause?'ok':'ko'}" onclick="togglePause()">${D.pause?'Réactiver':'Suspendre tout'}</button></div></section>`;}
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.t===tab));}
async function togglePause(){const p=!D.pause;await modifier(d=>{d.pause=p;});}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{if(tab===b.dataset.t&&!sel)return;sel=null;tab=b.dataset.t;if(tab!=='valider')nav();else if(history.state&&history.state.tab!=='valider')history.pushState({tab,sel:null},'');render();scrollTo(0,0);});
history.replaceState({tab:'valider',sel:null},'');
addEventListener('popstate',e=>{const s=e.state||{tab:'valider',sel:null};tab=s.tab||'valider';sel=s.sel||null;render();scrollTo(0,0);});
if('serviceWorker' in navigator){const had=!!navigator.serviceWorker.controller;let rl=false;
 navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!rl&&!tchatOccupe()&&!document.activeElement?.matches?.('input,textarea')){rl=true;location.reload();}});
 navigator.serviceWorker.register('sw.js').then(r=>{const maj=()=>r.update().catch(()=>{});setInterval(maj,300000);
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'){maj();if(!sel&&tab!=='reglages'&&tab!=='tchat')load();}});}).catch(()=>{});}
load();chargerTchat();
