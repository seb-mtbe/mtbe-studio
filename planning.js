// Planning décidé par l'agent (seb lui a confié le choix des sujets, des dates et des heures).
// Ce bouton ne sert qu'à une chose : l'accord de seb pour publier les vidéos qu'il voit ici.
let PL=null;
const plV=p=>p.id&&D.videos.find(v=>v.id===p.id);
const plEtat=()=>PL&&D&&D.planning&&D.planning.id===PL.id?D.planning.etat:'proposé';
const plJour=p=>new Date(p.date+'T12:00').toLocaleDateString('fr-FR',{weekday:'short',day:'numeric',month:'short'})+' · '+Object.entries(p.heures).sort((a,b)=>a[1]<b[1]?-1:1).map(([n,h])=>RES[n]+' '+hTxt(h)).join(', ');
// Ce qui attend un accord : les rendus « à valider » à venir, et les versions courtes des publications Metricool.
const plAVenir=p=>p.date+Object.values(p.heures).sort()[0]>Object.values(heureParis(new Date())).join('');
const plRendus=()=>PL.publications.filter(p=>plAVenir(p)&&plV(p)&&plV(p).statut==='à valider'&&plV(p).date===p.date);
const plCourtes=()=>plEtat()==='proposé'?PL.publications.filter(p=>p.metricool&&plAVenir(p)):[];
function plAvance(p){if(p.metricool)return {proposé:'déjà programmée, version courte à valider','à transmettre':'version courte validée',accepté:'version courte en cours de mise en place',appliqué:'version courte programmée'}[plEtat()];
 const v=plV(p);return !v?'en fabrication':v.statut==='validé'?'validée':v.statut==='publié'?'publiée':v.statut;}
const plOuverts=new Set();
function plLigne(p,i){const v=plV(p),m=p.video||(v&&media(v)),l=p.legendes||(v&&v.legendes)||{};
 return `<details class="pl" ${plOuverts.has(i)?'open':''} ontoggle="this.open?plOuverts.add(${i}):plOuverts.delete(${i})"><summary><small>${esc(plJour(p))}</small><b>${esc(p.titre)}</b><small>But : ${esc(p.but)} · ${esc(plAvance(p))}</small></summary><p class="note">${esc(p.pourquoi)}</p>${m?rendu(m):''}${l.instagram?`<div class="leg">${esc(l.instagram)}</div>`:''}</details>`;}
function plHTML(){if(!PL)return '';const e=plEtat(),nb=plRendus().length+plCourtes().length,li=l=>`<ul>${l.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`;
 const s=e==='à transmettre'?'<p class="rate">Vidéos validées, mais l’agent n’a pas été prévenu.</p><div class="actions"><button class="pri" onclick="unSeul(plTransmettre)">Prévenir l’agent</button></div>':e==='accepté'?'<p class="note">L’agent programme tes vidéos dans Metricool…</p>':e==='appliqué'?'<p class="fait">✓ Planning en place</p>':'';
 const bt=nb?`<div class="actions"><button class="ok" onclick="plAccepter()">Valider les ${nb} vidéos prêtes</button><button onclick="plDiscuter()">Changer quelque chose</button></div><p class="note">Touche une ligne pour voir la vidéo. Celles en fabrication te seront montrées ensuite.</p>`:'';
 return `<section class="card ana"><h3>${esc(PL.titre)}</h3>${s}${bt}<h4>Ce que je vois</h4><p>${esc(PL.constat)}</p><h4>Ce que j’ai décidé</h4>${li(PL.decisions)}<h4>Le calendrier</h4>${PL.publications.map(plLigne).join('')}<h4>Comment je vérifie</h4>${li(PL.objectifs)}</section>`;}
function plAccepter(){
 if(!cfg().tok)return toast('Il manque le jeton (Réglages) : rien n’a été enregistré.');
 if(D.pause)return toast('Tout est en pause. Réactive dans Réglages.');
 const r=plRendus().map(p=>({id:p.id,m:media(plV(p)),t:plV(p).titre})),c=plCourtes();
 if(!confirm(`Valider ces vidéos pour Instagram, Facebook et TikTok ? Elles partiront toutes seules aux dates prévues.\n\n${[...c.map(p=>p.titre+' (version courte)'),...r.map(x=>x.t)].map(x=>'• '+x).join('\n')}`))return;
 const id=PL.id,vu=JSON.stringify(PL);
 unSeul(async()=>{
  let enLigne;try{enLigne=JSON.stringify(await (await fetch('planning.json?'+Date.now())).json());}catch(e){return toast('Pas de connexion : rien n’a été enregistré.');}
  if(enLigne!==vu){PL=JSON.parse(enLigne);render();return toast('Le planning vient d’être mis à jour : regarde-le d’abord.');}
  if(!await modifier(d=>{for(const x of r){const v=d.videos.find(y=>y.id===x.id);
    if(!v||media(v)!==x.m||v.statut!=='à valider')throw new Error(`« ${x.t} » vient de changer, regarde la nouvelle version d’abord.`);
    v.statut='validé';v.note='';if(tkSuit(v))v.tiktok={...(v.tiktok||{}),etat:'demandé',media:x.m};}
   d.planning={id,etat:'à transmettre'};}))return;
  await plTransmettre();});}
async function plTransmettre(){const id=PL.id,poser=e=>modifier(d=>{if(d.planning&&d.planning.id===id)d.planning.etat=e;});
 // l'état est écrit avant l'envoi : l'agent ne peut pas lire un accord incomplet
 if(!await poser('accepté'))return;
 try{await direAgent('Je valide les vidéos du planning. Programme-les.','planning:'+id);}catch(e){await poser('à transmettre');toast('L’agent n’a pas pu être prévenu : '+e.message);}}
function plDiscuter(){LS.setItem('tchatBrouillon','Sur le planning, je veux changer : ');document.querySelector('nav [data-t=tchat]').click();const z=$('#msg');if(z)z.focus();}
function ecartesHTML(){const l=D.videos.filter(v=>v.statut==='écarté');return l.length?`<details class="card"><summary>Contenus retirés (${l.length})</summary>${l.map(v=>`<div class="lp2"><span>${esc(v.titre)}${PL&&PL.ecarter[v.id]?`<br><small class="note">${esc(PL.ecarter[v.id])}</small>`:''}</span><button onclick="setS('${v.id}','à valider')">Remettre</button></div>`).join('')}</details>`:'';}
