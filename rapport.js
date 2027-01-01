// Rapports par réseau (onglet Stats) : chiffres de stats.json, analyse et décisions de l'agent dans analyse.json.
let AN=null,rNet=localStorage.getItem('rNet')||'tout',rJ=+(localStorage.getItem('rJ')||30);
const RES={instagram:'Instagram',tiktok:'TikTok',facebook:'Facebook'},NETS=Object.keys(RES);
const nf=n=>n==null||isNaN(n)?'–':Math.round(n).toLocaleString('fr-FR'),
 pct=x=>x==null?'–':x.toLocaleString('fr-FR',{maximumFractionDigits:1})+' %',
 secs=v=>{const s=v.duree_moy_ms!=null?v.duree_moy_ms/1000:v.duree_moy_s;return s==null?'':s.toLocaleString('fr-FR',{maximumFractionDigits:1})+' s regardées';},
 jma=d=>new Date(d+'T12:00').toLocaleDateString('fr-FR',{day:'numeric',month:'short'}),
 isoJ=d=>new Date(d.getTime()-d.getTimezoneOffset()*6e4).toISOString().slice(0,10),
 inter=v=>(v.likes||0)+(v.commentaires||0)+(v.partages||0)+(v.enregistrements||0),
 som=(l,f)=>l.reduce((a,x)=>a+(f(x)||0),0);
const debut=()=>{const d=new Date();d.setDate(d.getDate()-rJ);return rJ?isoJ(d):'0000';};
function bilan(n){const r=ST.reseaux[n],d0=debut(),p=(r.videos||[]).filter(v=>v.date>=d0),m=p.filter(v=>v.vues!=null),ab=r.abonnes||[],fin=ab.at(-1),av=ab.filter(x=>x.date<=d0).at(-1)||ab[0];
 const vues=m.length?som(m,v=>v.vues):null,it=som(p,inter),j=(r.jours||[]).filter(x=>x.date>=d0);
 return {n,p,vues,it,taux:vues?som(m,inter)/vues*100:null,ab:fin?fin.valeur:null,abD:fin&&av&&av!==fin?fin.valeur-av.valeur:null,abDep:av&&av.date,j,visites:j.length?som(j,x=>x.visites):null,clics:j.some(x=>x.clics!=null)?som(j,x=>x.clics):null,courbe:ab.filter(x=>x.date>=d0)};}
const tuile=(l,v,s='')=>`<div class="tuile"><small>${l}</small><b>${v}</b><i>${s}</i></div>`;
const segm=(opts,cur,fn)=>`<div class="segm">${opts.map(([v,l])=>`<button class="${v===cur?'on':''}" aria-pressed="${v===cur}" onclick="${fn}('${v}')">${l}</button>`).join('')}</div>`;
function setNet(v){rNet=v;LS.setItem('rNet',v);render();}function setPer(v){rJ=+v;LS.setItem('rJ',v);render();}
// Repères d'axe ronds (0, milieu, haut)
function haut(m){if(m<=4)return 4;const p=10**Math.floor(Math.log10(m));return [1,2,4,6,8,10].map(x=>x*p).find(x=>x>=m);}
function dire(el,t){const g=el.closest('.graph');g.querySelectorAll('.vu').forEach(x=>x.classList.remove('vu'));el.classList.add('vu');g.querySelector('.lu').textContent=t;}
function colonnes(pts,unite){if(!pts.length)return '';const W=320,H=140,g=34,b=20,t=16,mx=haut(Math.max(...pts.map(p=>p.v))),pas=(W-g)/pts.length,l=Math.min(24,pas-2),y=v=>t+(H-t-b)*(1-v/mx),som0=pts.reduce((a,p)=>p.v>a.v?p:a),k=Math.ceil(pts.length/5);
 return `<div class="graph"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(pts.map(p=>jma(p.d)+' : '+p.v+' '+unite).join(', '))}">${[0,mx/2,mx].map(v=>`<line x1="${g}" x2="${W}" y1="${y(v)}" y2="${y(v)}" class="gr"/><text x="${g-6}" y="${y(v)+3}" text-anchor="end">${nf(v)}</text>`).join('')}
${pts.map((p,i)=>{const x=g+pas*i+(pas-l)/2,h=y(0)-y(p.v),r=Math.min(4,h,l/2);return `<g onpointerenter="dire(this,'${jma(p.d)} : ${nf(p.v)} ${unite}')" onclick="dire(this,'${jma(p.d)} : ${nf(p.v)} ${unite}')"><rect x="${g+pas*i}" y="${t}" width="${pas}" height="${H-t}" fill="transparent"/>${p.v?`<path class="col" d="M${x},${y(0)}v${-(h-r)}q0,${-r} ${r},${-r}h${l-2*r}q${r},0 ${r},${r}v${h-r}z"/>`:''}${p===som0&&p.v?`<text x="${Math.min(W-12,Math.max(g+12,x+l/2))}" y="${y(p.v)-4}" text-anchor="middle" class="val">${nf(p.v)}</text>`:''}${(pts.length-1-i)%k===0?`<text x="${Math.min(W-16,x+l/2)}" y="${H-5}" text-anchor="middle">${jma(p.d)}</text>`:''}</g>`;}).join('')}</svg><p class="lu note">Touche une colonne pour lire sa valeur.</p></div>`;}
function courbe(pts){if(pts.length<2)return '<p class="note">La courbe apparaît à partir de deux relevés.</p>';const W=320,H=110,g=34,b=20,t=14,v=pts.map(p=>p.valeur),mx=Math.max(haut(Math.max(...v)),4),x0=+new Date(pts[0].date),dx=+new Date(pts.at(-1).date)-x0||1,x=p=>g+6+(W-g-24)*(new Date(p.date)-x0)/dx,y=n=>t+(H-t-b)*(1-n/mx),f=pts.at(-1);
 return `<div class="graph"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${pts.map(p=>jma(p.date)+' : '+p.valeur+' abonnés').join(', ')}">${[0,mx/2,mx].map(n=>`<line x1="${g}" x2="${W}" y1="${y(n)}" y2="${y(n)}" class="gr"/><text x="${g-6}" y="${y(n)+3}" text-anchor="end">${nf(n)}</text>`).join('')}<polyline class="lig" points="${pts.map(p=>x(p)+','+y(p.valeur)).join(' ')}"/>
${pts.map(p=>`<g onpointerenter="dire(this,'${jma(p.date)} : ${p.valeur} abonnés')" onclick="dire(this,'${jma(p.date)} : ${p.valeur} abonnés')"><circle cx="${x(p)}" cy="${y(p.valeur)}" r="12" fill="transparent"/><circle class="pt" cx="${x(p)}" cy="${y(p.valeur)}" r="4"/></g>`).join('')}<text class="val" x="${x(f)+8}" y="${y(f.valeur)+4}">${f.valeur}</text><text x="${x(pts[0])}" y="${H-5}" text-anchor="middle">${jma(pts[0].date)}</text><text x="${Math.min(W-16,x(f))}" y="${H-5}" text-anchor="middle">${jma(f.date)}</text></svg><p class="lu note">Touche un point pour lire sa valeur.</p></div>`;}
function barres(t,l){const mx=Math.max(...l.map(x=>x.v||0),1);return `<h4>${t}</h4>${l.map(x=>`<div class="bar"><span>${x.l}</span><div><i style="width:${x.v?Math.max(1.5,x.v/mx*100):0}%"></i></div><b>${nf(x.v)}</b></div>`).join('')}`;}
function analyseHTML(){const a=AN&&AN[rNet==='tout'?'general':rNet];if(!a)return '';
 const b=(t,x)=>x?`<h4>${t}</h4><p>${esc(x)}</p>`:'';
 return `<section class="card ana"><h3>L’analyse de ton agent</h3><div class="meta">${rNet==='tout'?'Tous les réseaux':RES[rNet]} · écrite le ${jma(AN.maj)}</div>${b('Ce que disent les chiffres',a.constat)}${b('Ce que ça veut dire',a.sens)}${b('Ce que je décide',a.decision)}${a.controle?b('Je vérifie le '+jma(a.controle.date),a.controle.critere):''}</section>`;}
function pubsHTML(l,multi){if(!l.length)return '<p class="note">Aucune publication sur la période.</p>';
 return l.sort((a,b)=>(b.vues??-1)-(a.vues??-1)).slice(0,15).map(v=>`<div class="lp"><div><b>${esc((v.titre||'Sans texte').split('\n')[0])}</b><small>${[multi&&RES[v.n],v.format,jma(v.date)+(v.heure?' à '+v.heure.replace(':',' h '):''),secs(v)].filter(Boolean).join(' · ')}</small></div><div><b>${v.approx?'≈ ':''}${nf(v.vues)}</b><small>vues</small></div><div><b>${nf(inter(v))}</b><small>interactions</small></div></div>`).join('');}
function statsHTML(){if(!ST)return '<p class="note">Statistiques indisponibles.</p>';
 let h=segm([['tout','Tout'],...Object.entries(RES)],rNet,'setNet')+segm([['7','7 jours'],['30','30 jours'],['0','Depuis le début']],''+rJ,'setPer')+analyseHTML();
 const B=NETS.map(bilan);
 if(rNet==='tout'){const vu=som(B,x=>x.vues),it=som(B,x=>x.it),vm=som(B,x=>x.vues?x.taux*x.vues/100:0);
  h+=`<section class="card"><h3>Vue d’ensemble</h3><div class="tuiles">${tuile('Vues',nf(vu))}${tuile('Interactions',nf(it))}${tuile('Taux d’interaction',vu?pct(vm/vu*100):'–')}${tuile('Abonnés',nf(som(B,x=>x.ab)))}${tuile('Publications',nf(som(B,x=>x.p.length)))}</div>
  ${barres('Vues des publications',B.map(x=>({l:RES[x.n],v:x.vues})))}${barres('Interactions',B.map(x=>({l:RES[x.n],v:x.it})))}${barres('Abonnés',B.map(x=>({l:RES[x.n],v:x.ab})))}</section>
  <section class="card"><h3>Meilleures publications</h3>${pubsHTML(B.flatMap(x=>x.p.map(v=>({...v,n:x.n}))),true)}</section>`;
 }else{const x=B.find(b=>b.n===rNet),r=ST.reseaux[rNet];
  const parJour=x.j.some(j=>j.vues),deb=x.j.findIndex(j=>j.vues),cum={};x.p.forEach(v=>{if(v.vues!=null)cum[v.date]=(cum[v.date]||0)+v.vues;});
  const pts=parJour?x.j.slice(deb).map(j=>({d:j.date,v:j.vues||0})):Object.keys(cum).sort().map(d=>({d,v:cum[d]}));
  h+=`<section class="card"><h3>${RES[rNet]}</h3><div class="tuiles">${tuile('Vues des publications',nf(x.vues))}${tuile('Interactions',nf(x.it))}${tuile('Taux d’interaction',pct(x.taux))}${tuile('Abonnés',nf(x.ab),x.abD==null?'':(x.abD>=0?'+':'−')+Math.abs(x.abD)+' depuis le '+jma(x.abDep))}${tuile('Publications',nf(x.p.length))}${x.visites!=null?tuile('Visites du profil',nf(x.visites)):''}${x.clics!=null?tuile('Clics sur le lien',nf(x.clics)):''}</div>
  ${pts.length?`<h4>${parJour?'Vues du compte, jour par jour':'Vues, selon la date de publication'}</h4>${colonnes(pts,'vues')}${parJour?'<p class="note">Compte entier : publications, stories et page. Le total dépasse donc celui des publications.</p>':''}`:''}
  <h4>Abonnés</h4>${courbe(x.courbe)}</section>
  <section class="card"><h3>Publications</h3>${pubsHTML(x.p)}${r.source?`<p class="note">${esc(r.source)}</p>`:''}${rNet==='tiktok'?tiktokForm():''}</section>`;}
 return h+`<p class="note">${ST.maj?'Relevé automatique Instagram et Facebook : '+jma(ST.maj)+', chaque matin. ':''}Interactions : j’aime, commentaires, partages et enregistrements.</p>`;}
function tiktokForm(){return `<details><summary>Ajouter un relevé TikTok</summary><p class="note">Plus simple : envoie une capture de tes chiffres dans le tchat, l’agent s’en occupe.</p><input id="tk-ab" type="number" placeholder="Abonnés aujourd’hui"><input id="tk-t" placeholder="Titre de la vidéo (facultatif)"><label class="note">Date de publication</label><input id="tk-j" type="date" value="${isoJ(new Date())}"><input id="tk-v" type="number" placeholder="Vues"><input id="tk-l" type="number" placeholder="J’aime"><input id="tk-c" type="number" placeholder="Commentaires"><input id="tk-d" type="number" step="0.1" placeholder="Durée moyenne regardée (s)"><button class="pri" style="width:100%" onclick="addTik()">Enregistrer</button></details>`;}
// Ajoute le relevé à la dernière version en ligne : n'écrase jamais le relevé automatique du matin.
async function addTik(){const val=s=>$(s).value===''?null:+$(s).value,auj=isoJ(new Date()),ab=val('#tk-ab'),t=$('#tk-t').value.trim(),v=val('#tk-v');
 if(ab==null&&v==null)return toast('Saisis au moins les abonnés ou les vues.');
 const n={id:'t'+Date.now(),titre:t||'Vidéo TikTok',date:$('#tk-j').value||auj,format:'Vidéo',vues:v,likes:val('#tk-l'),commentaires:val('#tk-c'),duree_moy_s:val('#tk-d')};
 for(let e=0;;e++)try{const f=await gh('/contents/stats.json'),s=JSON.parse(decodeURIComponent(escape(atob(f.content.replace(/\n/g,''))))),r=s.reseaux.tiktok;
   if(ab!=null)r.abonnes=r.abonnes.filter(x=>x.date!==auj).concat([{date:auj,valeur:ab}]);if(v!=null)r.videos.push(n);
   await gh('/contents/stats.json',{method:'PUT',body:JSON.stringify({message:'Relevé TikTok',sha:f.sha,content:btoa(unescape(encodeURIComponent(JSON.stringify(s,null,1))))})});ST=s;render();return toast('Enregistré');
  }catch(x){if(e<3&&/409|422/.test(x.message)){await new Promise(r=>setTimeout(r,700*(e+1)));continue;}return toast('Rien n’a été enregistré : '+x.message);}}
