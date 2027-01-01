// Planning proposé par l'agent : un seul accord pour l'ensemble, donné ici par seb.
// Sans cet accord, rien ne bouge : ni les vidéos validées, ni les publications Metricool.
let PL=null;
const plEtat=()=>PL&&D&&D.planning&&D.planning.id===PL.id?D.planning.etat:'proposé';
const plJour=p=>new Date(p.date+'T'+p.heure).toLocaleDateString('fr-FR',{weekday:'short',day:'numeric',month:'short'})+' · '+p.heure.replace(':',' h ');
const plOuverts=new Set();
// Une vidéo « à fabriquer » affiche son avancement réel dès que son rendu est déposé à la même date.
function plAvance(p){if(p.etat!=='à fabriquer')return p.etat;const v=D.videos.find(x=>x.date===p.date&&!['écarté','à modifier'].includes(x.statut)&&(p.remplace?x.id===p.remplace:!PL.publications.some(q=>q.remplace===x.id)));return v?(v.statut==='à valider'?'rendu prêt, à valider plus bas':v.statut):p.etat;}
function plHTML(){if(!PL)return '';const e=plEtat();
 const l=PL.publications.map((p,i)=>`<details class="pl" ${plOuverts.has(i)?'open':''} ontoggle="this.open?plOuverts.add(${i}):plOuverts.delete(${i})"><summary><small>${esc(plJour(p))}</small><b>${esc(p.titre)}</b><small>But : ${esc(p.but)} · ${esc(plAvance(p))}</small></summary><p class="note">${esc(p.pourquoi)} ${p.reseaux.map(n=>RES[n]).join(', ')}.</p>${p.video?rendu(p.video):''}${p.legendes?`<div class="leg">${esc(p.legendes.instagram)}</div>`:''}</details>`).join('');
 const corps=`<h4>Ce que je vois</h4><p>${esc(PL.constat)}</p><h4>Ce que je décide</h4><ul>${PL.decisions.map(x=>`<li>${esc(x)}</li>`).join('')}</ul><h4>Le calendrier</h4>${l}
<h4>Ce que je retire</h4><p class="note">${Object.entries(PL.ecarter).map(([i,r])=>{const v=D.videos.find(x=>x.id===i);return v?`${esc(v.titre)} (${esc(r)})`:'';}).filter(Boolean).join(' · ')}</p>
<h4>Comment je vérifie</h4><ul>${PL.objectifs.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`;
 if(e==='proposé')return `<section class="card ana"><h3>${esc(PL.titre)}</h3>${corps}<div class="actions"><button class="ok" onclick="plAccepter()">Valider ce planning</button><button onclick="plDiscuter()">Changer quelque chose</button></div><p class="note">Chaque vidéo à fabriquer te sera montrée avant de partir.</p></section>`;
 const s=e==='appliqué'?'<p class="fait">✓ Planning en place</p>':e==='accepté'?'<p class="note">Planning validé. L’agent met tes publications Metricool à jour…</p>':'<p class="rate">Planning validé, mais l’agent n’a pas été prévenu.</p><div class="actions"><button class="pri" onclick="unSeul(plTransmettre)">Prévenir l’agent</button></div>';
 return `<section class="card ana"><h3>${esc(PL.titre)}</h3>${s}<details><summary>Revoir le planning</summary>${corps}</details></section>`;}
function plAccepter(){
 if(!cfg().tok)return toast('Il manque le jeton (Réglages) : rien n’a été enregistré.');
 if(!confirm('Valider ce planning ? Tes 4 vidéos Metricool seront remplacées par les versions courtes sur Instagram, Facebook et TikTok, les doublons seront retirés, et « Trouve ton prochain sentier » partira aussi sur TikTok le 13 janvier.'))return;
 const id=PL.id,vu=JSON.stringify(PL);
 unSeul(async()=>{
  let enLigne;try{enLigne=JSON.stringify(await (await fetch('planning.json?'+Date.now())).json());}catch(e){return toast('Pas de connexion : rien n’a été enregistré.');}
  if(enLigne!==vu){PL=JSON.parse(enLigne);render();return toast('Le planning vient d’être mis à jour : regarde-le d’abord.');}
  if(!await modifier(d=>{const libre=v=>v&&v.statut!=='publié'&&!Object.keys(v.publie||{}).length;
   for(const i of Object.keys(PL.ecarter)){const v=d.videos.find(x=>x.id===i);if(libre(v)&&!(v.statut==='validé'&&passe(v)))v.statut='écarté';}
   for(const i of PL.tiktok){const v=d.videos.find(x=>x.id===i);if(libre(v)&&v.statut==='validé'&&tkSuit(v))v.tiktok={...(v.tiktok||{}),etat:'demandé',media:media(v)};}
   d.planning={id,etat:'à transmettre'};}))return;
  await plTransmettre();});}
async function plTransmettre(){const id=PL.id,poser=e=>modifier(d=>{if(d.planning&&d.planning.id===id)d.planning.etat=e;});
 // l'état est écrit avant l'envoi : l'agent ne peut pas lire un accord incomplet
 if(!await poser('accepté'))return;
 try{await direAgent('Je valide le planning de janvier. Mets-le en place.','planning:'+id);}catch(e){await poser('à transmettre');toast('L’agent n’a pas pu être prévenu : '+e.message);}}
function plDiscuter(){LS.setItem('tchatBrouillon','Sur le planning de janvier, je veux changer : ');document.querySelector('nav [data-t=tchat]').click();const z=$('#msg');if(z)z.focus();}
function ecartesHTML(){const l=D.videos.filter(v=>v.statut==='écarté');return l.length?`<details class="card"><summary>Contenus retirés (${l.length})</summary>${l.map(v=>`<div class="lp2"><span>${esc(v.titre)}</span><button onclick="setS('${v.id}','à valider')">Remettre</button></div>`).join('')}</details>`:'';}
