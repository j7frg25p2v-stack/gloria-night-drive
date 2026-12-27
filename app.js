import * as T from 'three';
import {OrbitControls} from './vendor/OrbitControls.js';
import {Car,manifest,file} from './car.js';
import * as X from './tex.js';
import * as DAY from './day.js';
import {TABS,PRESETS,NOW,L} from './catalog.js';
const $=i=>document.getElementById(i),cv=$('c'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
// ---- state
let saved=null;try{saved=JSON.parse(localStorage.getItem('gloria-y33'))}catch{}
const hot=window.claude?.hot?.data;
const st=Object.assign({c:{...PRESETS[1][3]},tab:'pre',lights:true,scene:'garage',mode:'photo',ang:'3'},saved,hot?.c?hot:null);st.c={...NOW,...st.c};
for(const k of Object.keys(st.c))if(!(k in NOW))delete st.c[k];for(const[,,S]of TABS)for(const s of S)if(s[0]!=='RANGE'&&s[0]!=='COLOR'&&!s[3].some(o=>o[0]===st.c[s[0]]))st.c[s[0]]=NOW[s[0]];fit(st.c);
function fit(c){for(const s of TABS[2][2])if(s[5]){const ok=s[5][c.wheel];if(!ok.includes(c[s[0]]))c[s[0]]=ok[0]}return c}let hist=[],cmp=false,view='hero';let DR=null,riding=null;
const keep=()=>{try{localStorage.setItem('gloria-y33',JSON.stringify({...st,mode:st.mode==='drive'?'3d':st.mode}))}catch{}window.claude?.hot?.snapshot?.(()=>st)};
// ---- renderer
const r=new T.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'});r.toneMapping=T.NeutralToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.shadowMap.autoUpdate=false;
// A reset of the graphics card (sleep, driver update, switch of cards) wipes textures and light maps for good: start over, the build is saved. Three times at most, so a broken card does not loop.
cv.addEventListener('webglcontextrestored',()=>{try{const k='gloria-reset',n=+sessionStorage.getItem(k)||0;if(n>=3)return;sessionStorage.setItem(k,n+1)}catch{return}location.reload()});
const sc=new T.Scene(),cam=new T.PerspectiveCamera(32,1,.08,120),ctl=new OrbitControls(cam,cv);ctl.enableDamping=!calm;ctl.minDistance=1.6;ctl.maxDistance=9.5;ctl.maxPolarAngle=1.53;ctl.enablePan=false;
const pm=new T.PMREMGenerator(r),key=new T.DirectionalLight(0xffffff,1);key.castShadow=true;key.shadow.mapSize.set(1024,1024);Object.assign(key.shadow.camera,{left:-3.6,right:3.6,top:3.6,bottom:-3.6,near:1,far:24});key.shadow.bias=-.0004;key.shadow.normalBias=.012;key.shadow.radius=6;key.shadow.blurSamples=16;sc.add(key,key.target);
// ---- real places: a panorama photo wraps the car, its lower half is projected onto the ground plane
const HT=1.65,stage=new T.Group();sc.add(stage);
const U={map:{value:null},fl:{value:null},rad:{value:20},beam:{value:0},k:{value:1}};
const VS='varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}';
const EQ='const float P=3.14159265;vec3 pano(vec3 d){d=normalize(d);float a=atan(d.z,d.x);vec2 u=vec2(a/(2.*P)+.5,asin(clamp(d.y,-1.,1.))/P+.5);return textureLod(map,u,0.).rgb;}';
const FS=EQ+`float n2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(n2(i),n2(i+vec2(1,0)),f.x),mix(n2(i+vec2(0,1)),n2(i+1.),f.x),f.y);}`;
const floorM=new T.ShaderMaterial({uniforms:U,vertexShader:VS,fragmentShader:'varying vec3 w;uniform sampler2D map,fl;uniform float beam;'+FS+`void main(){vec3 c=pano(w-vec3(0.,${HT},0.));vec2 q=w.xz/12.+.5;float e=smoothstep(5.9,4.6,max(abs(w.x),abs(w.z)));if(e>0.)c=mix(c,texture2D(fl,vec2(q.x,1.-q.y)).rgb,e);
 float far=length(cameraPosition-w),g=smoothstep(7.,1.5,far);c*=1.+g*(.30*(vn(w.xz*260.)-.5)+.22*(vn(w.xz*95.)-.5));
 if(beam>0.){float s=0.;for(int i=0;i<2;i++){vec2 o=w.xz-vec2(2.25,i==0?.55:-.55);float x=max(o.x,0.),y=o.y/(.30+.30*x);s+=smoothstep(.25,1.5,x)*exp(-y*y)*1.5/(1.+.16*x*x);}c+=c*s*beam*vec3(1.,.90,.72)+s*beam*.010*vec3(1.,.9,.72);}
 gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
}`});
const wallM=new T.ShaderMaterial({uniforms:U,vertexShader:VS,side:T.BackSide,depthWrite:false,fragmentShader:'varying vec3 w;uniform sampler2D map;'+EQ+`void main(){gl_FragColor=vec4(pano(w-vec3(0.,${HT},0.)),1.);
#include <colorspace_fragment>
}`});
const disc=new T.Mesh(new T.CircleGeometry(1,96),floorM);disc.rotation.x=-Math.PI/2;const wall=new T.Mesh(new T.SphereGeometry(1,96,48,0,2*Math.PI,0,Math.PI/2),wallM);wall.renderOrder=-2;disc.renderOrder=-1;stage.add(disc,wall);
const shM=new T.ShadowMaterial({opacity:.3,transparent:true}),sh=new T.Mesh(new T.PlaneGeometry(16,16),shM);sh.rotation.x=-Math.PI/2;sh.position.y=.002;sh.receiveShadow=true;stage.add(sh);
const blM=new T.MeshBasicMaterial({map:X.blob(),transparent:true,depthWrite:false,opacity:.95,toneMapped:false}),bl=new T.Mesh(new T.PlaneGeometry(6.0,3.05),blM);bl.rotation.x=-Math.PI/2;bl.position.set(-.09,.004,0);bl.renderOrder=1;stage.add(bl);
const b64=async f=>{const t=(await(await fetch(f)).json()).b64,q=atob(t),o=new Uint8Array(q.length);for(let i=0;i<q.length;i++)o[i]=q.charCodeAt(i);return o};
const img=u=>new Promise((y,n)=>{const i=new Image();i.onload=()=>y(i);i.onerror=()=>n(new Error('Не загрузился фон'));i.src=u});
// panorama + true brightness of the lamps -> lighting and reflections
function lightmap(im,hot){const W=2048,H=1024,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0,W,H);const p=g.getImageData(0,0,W,H).data,L=new Float32Array(256),f=new Uint16Array(W*H*4),h=T.DataUtils.toHalfFloat,one=h(1);
  for(let i=0;i<256;i++){const s=i/255;L[i]=s<=.04045?s/12.92:((s+.055)/1.055)**2.4}
  const n=hot.length/8,ix=new Uint32Array(hot.buffer,0,n),lo=new Float32Array(512*256*3);for(let i=0;i<n;i++){const o=n*4+i*4,e=2**(hot[o+3]-136);for(let j=0;j<3;j++)lo[ix[i]*3+j]=hot[o+j]*e}
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4,o=((H-1-y)*W+x)*4,a=L[p[i]],b=L[p[i+1]],d=L[p[i+2]],m=Math.max(a,b,d),t=Math.min(1,Math.max(0,(m-.70)/.2)),q=((y>>2)*512+(x>>2))*3;f[o]=h(a+(Math.max(lo[q],a)-a)*t);f[o+1]=h(b+(Math.max(lo[q+1],b)-b)*t);f[o+2]=h(d+(Math.max(lo[q+2],d)-d)*t);f[o+3]=one}
  const t=new T.DataTexture(f,W,H,T.RGBAFormat,T.HalfFloatType);t.mapping=T.EquirectangularReflectionMapping;t.minFilter=t.magFilter=T.LinearFilter;t.wrapS=T.RepeatWrapping;t.needsUpdate=true;const e=pm.fromEquirectangular(t).texture;t.dispose();return e}
const SC={night:{n:'Площадь ночью',rad:12.5,key:[-2.2,6.2,6.6],kc:0xffdcae,ki:1.3,sh:.26,ei:1.35,bm:.9,gl:1},garage:{n:'Автосервис',rad:10.5,key:[2.5,9,3.4],kc:0xf4fbff,ki:.7,sh:.15,ei:1.1,bm:.12,gl:.5},dusk:{n:'Набережная',rad:13,key:[4.5,6.5,-2.2],kc:0xffe0bd,ki:.8,sh:.22,ei:1.1,bm:.3,gl:.75}},envs={};
async function setScene(k){if(!SC[k])k='night';const s=SC[k];$('scene').textContent='Загружаю место';const e=envs[k]??=await(async()=>{const[a,f,h]=await Promise.all([img(`scene/${k}.jpg`),img(`scene/${k}_floor.jpg`),b64(`scene/${k}.json`)]);const mk=(i,w)=>{const t=new T.Texture(i);t.colorSpace=T.SRGBColorSpace;t.wrapS=w?T.RepeatWrapping:T.ClampToEdgeWrapping;t.generateMipmaps=!w;t.minFilter=w?T.LinearFilter:T.LinearMipmapLinearFilter;t.anisotropy=w?1:16;t.needsUpdate=true;return t};return{map:mk(a,1),fl:mk(f,0),env:lightmap(a,h)}})();
  U.map.value=e.map;U.fl.value=e.fl;U.rad.value=s.rad;disc.scale.setScalar(s.rad*1.015);wall.scale.setScalar(s.rad*1.0005);sc.environment=e.env;sc.environmentIntensity=s.ei;key.position.set(...s.key);key.color.set(s.kc);key.intensity=s.ki;shM.opacity=s.sh;car.glow=s.gl;U.k.value=s.bm;beam();$('scene').textContent=s.n;r.shadowMap.needsUpdate=true;need()}
function beam(){const s=SC[st.scene]||SC.night;U.beam.value=st.lights?s.bm:0;for(const q of car.glows||[])q.material.opacity=s.gl}
// ---- views: position, target
const VW={hero:[[5.0,1.42,3.7],[.35,.58,.05]],front:[[4.9,.95,1.9],[1.75,.48,.12]],side:[[.4,1.0,6.6],[0,.60,0]],rear:[[-5.3,1.35,3.1],[-1.3,.62,.1]],wheel:[[2.9,.72,3.1],[1.25,.40,.75]],hood:[[4.5,2.5,1.6],[1.2,.75,0]],free:[[0,0,0],[0,0,0]],exh:[[-4.7,.62,1.9],[-2.3,.35,.25]]};
let tw=null;function go(v,now){view=v;const[p,t]=VW[v],w=cv.clientWidth/cv.clientHeight,n=v==='side'?1.75:1.25,k=w<n?Math.min(2,n/w):1,P=new T.Vector3(...p),Q=new T.Vector3(...t);P.sub(Q).multiplyScalar(k).add(Q);if(now||calm){tw=null;cam.position.copy(P);ctl.target.copy(Q);ctl.update();need();return}tw={t:0,a:new T.Spherical().setFromVector3(cam.position.clone().sub(ctl.target)),b:new T.Spherical().setFromVector3(P.clone().sub(Q)),p:ctl.target.clone(),q:Q};let d=tw.b.theta-tw.a.theta;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;tw.b.theta=tw.a.theta+d;need()}
let dirty=3,last=0;const need=()=>{dirty=Math.max(dirty,4)};ctl.addEventListener('change',need);ctl.addEventListener('start',()=>{tw=null});
function size(){if(st.mode==='drive'){dsize();return}const w=cv.clientWidth,h=cv.clientHeight;r.setPixelRatio(Math.min(devicePixelRatio,2));r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();need()}
const ro=new ResizeObserver(()=>{size();if(st.mode!=='drive'&&!tw&&!moved)go(view,true)});let moved=false;ctl.addEventListener('start',()=>moved=true);
function loop(t){requestAnimationFrame(loop);const dt=Math.min(.05,(t-last)/1000);last=t;if(st.mode==='drive'){if(DR?.live&&!window.__still)UI?.frame(dt,t);return}if(tw){tw.t=Math.min(1,tw.t+dt/1.0);const e=tw.t<.5?4*tw.t**3:1-(2-2*tw.t)**3/2,s=new T.Spherical(...['radius','phi','theta'].map(k=>tw.a[k]+(tw.b[k]-tw.a[k])*e));ctl.target.lerpVectors(tw.p,tw.q,e);cam.position.setFromSpherical(s).add(ctl.target);if(tw.t>=1)tw=null;need()}ctl.update();if(dirty>0&&!window.__still){dirty--;r.render(sc,cam)}}
// ---- car
const car=new Car();sc.add(car.root);let prev={},busy=Promise.resolve(),live=false,booting=null;
const eff=c=>({...c,lip:c.front==='gt'?c.lip:'none',rlip:c.rear==='gt'?c.rlip:0,lights:st.lights});
function push(){if(DR?.live)return busy;if(st.mode==='photo'&&$('v').dataset.m)angle(st.ang);if(!live)return busy;busy=busy.then(async()=>{const c=eff(cmp?NOW:st.c);await car.apply(c,prev);prev=c;beam();r.shadowMap.needsUpdate=true;need()}).catch(e=>{console.error(e);$('sub').textContent='Не загрузилась деталь. Проверь сеть и выбери её ещё раз.';prev={}});return busy}
function set(o,v){hist.push({...st.c});if(hist.length>60)hist.shift();Object.assign(st.c,o);fit(st.c);if(v)show(v,st.c);if(cmp){cmp=false;$('cmp').setAttribute('aria-pressed',false)}keep();push();draw();if(v){moved=false;go(v)}}
// ---- panel
const esc=s=>String(s).replace(/[&<>"']/g,m=>`&#${m.charCodeAt(0)};`);const same=c=>PRESETS.find(p=>Object.keys(NOW).every(k=>p[3][k]===c[k]));
const TN=[['pre','Готовые'],...TABS.map(t=>[t[0],t[1]]),['list','Список']];
const nf=v=>String(v).replace(/\B(?=(\d{3})+$)/g,'\u202f'),pr=p=>p?p.c==='$'?`$${nf(p.v)}`:`${nf(p.v)}\u00a0${p.c}`:'';
function note(o){return o&&(o[2]||o[3]||o[4])?`<p class="n">${esc(o[2]||'')}${o[3]?` <b>${o[3].k?'Набор ':''}${pr(o[3])}</b>`:''}${o[4]?`<br><a href="${L[o[4]][1]}" target="_blank" rel="noopener">${esc(L[o[4]][0])}</a>`:''}</p>`:''}
// shopping list: [part, choice, price text, link key]; a kit is paid once
function items(){const a=[],kit=new Set(),sum={};const c=eff(st.c),jp=['front','side','rear'].some(k=>c[k]==='jp');
  for(const[,,S]of TABS)for(const s of S){if(s[0]==='RANGE')continue;if(s[0]==='COLOR'){const k=s[3];if(st.c[k]!==NOW[k]&&k==='color')a.push(['Цвет кузова',(s[4].find(q=>q[0]===st.c[k])||[0,st.c[k]])[1]]);continue}
    const v=c[s[0]];if(v===NOW[s[0]])continue;const o=s[3].find(q=>q[0]===v);if(!o||(s[0]==='rim'&&c.wheel!=='five'))continue;if(s[0]==='dia')continue;let p=o[3],t=p?pr(p):o[4]?'цена по запросу':'';if(s[0]==='spoiler'&&v==='jp'&&jp){t='в наборе';p=null}if(p?.k){if(kit.has(p.k)){t='в наборе';p=null}else{kit.add(p.k);t='набор '+pr(p)}}if(p)sum[p.c]=(sum[p.c]||0)+p.v;a.push([s[1],o[1],t,o[4]])}
  if(c.dia!==NOW.dia||c.width!==NOW.width||c.track!==NOW.track||c.wheel!==NOW.wheel)a.push(['Параметры дисков',`${c.dia}″ × ${String(c.width).replace('.',',')}J, 5×114,3, ЦО 66,1. Вылет примерно ET${et(c)}`]);
  const seen=new Set();for(const i of a){if(i[3]&&seen.has(i[3]))i[3]=null;seen.add(i[3])}a.sum=Object.entries(sum).map(([c,v])=>pr({c,v})).join(' + ');return a}
const et=c=>Math.round(c.width*12.7+6.35-(c.track-.783)*1000);
function draw(){
  $('n').innerHTML=TN.map(([k,n])=>`<button role="tab" id="tab-${k}" data-t="${k}" aria-selected="${st.tab===k}">${n}</button>`).join('');
  const o=$('o'),y=o.scrollTop,c=st.c;let h='';
  if(st.tab==='pre'){const s=same(c);h=`<section><h2>Готовые сборки</h2><div class="g p">${PRESETS.map(p=>`<button data-p="${p[0]}" aria-pressed="${s===p}"><b>${p[1]}</b><span>${p[2]}</span></button>`).join('')}</div><p class="n">Начни со сборки и меняй любую деталь в соседних вкладках. На фото меняются цвет и детали, ракурсы переключаются внизу. В 3D машину можно крутить, а кнопка «Прокатиться» выпускает её на дорогу.</p></section><section><h2>Откуда взяты формы</h2><p class="n">Дневные ракурсы сделаны на фото белой Gloria, которые ты прислал: я перекрасил её в твой цвет и заменил детали. Ночной кадр сделан на фото твоей машины. K-Break, Aimgain и Junction Produce построены по фотографиям продавцов и живой машины, но не по чертежам, поэтому сантиметр-другой может отличаться. В списке только то, что можно заказать. Все комплекты для машин до июня 1997 года, перед заказом сверь свой год.</p></section>`}
  else if(st.tab==='list'){const a=items();h=`<section><h2>${a.length?'Список покупок':'Пока всё как сейчас'}</h2>${a.length?`<ul>${a.map(i=>`<li>${i[2]?`<span class="r">${esc(i[2])}</span>`:''}<b>${esc(i[0])}</b><span>${esc(i[1])}</span>${i[3]?`<br><a href="${L[i[3]][1]}" target="_blank" rel="noopener">${esc(L[i[3]][0])}</a>`:''}</li>`).join('')}</ul><p class="t">Итого ${a.sum||'пока без цен'}</p><button class="w" id="copy">Скопировать список</button><p class="n">Цены со страниц продавцов, без доставки, покраски и установки. У Aimgain, выхлопа K-Break и пневмы прайс старый, закладывай больше. Обвес приходит неокрашенным.</p>`:'<p class="n">Выбери сборку или поменяй деталь, и она появится здесь.</p>'}</section>`}
  else{const S=TABS.find(t=>t[0]===st.tab)[2];h=S.map((s,i)=>{if(s[0]==='RANGE')return`<section><h2>${s[1]}</h2>${s[3].map(q=>`<label for="r-${q[0]}">${q[1]}<output id="o-${q[0]}">${q[5](c[q[0]])}</output><input type="range" id="r-${q[0]}" data-r="${q[0]}" data-v="${s[2]}" min="${q[2]}" max="${q[3]}" step="${q[4]}" value="${c[q[0]]}"></label>`).join('')}</section>`;
    if(s[0]==='COLOR')return`<section><h2>${s[1]}</h2><div class="s">${s[4].map(q=>`<button style="background:${q[0]}" data-c="${s[3]}" data-x="${q[0]}" data-v="${s[2]}" title="${q[1]}" aria-label="${q[1]}" aria-pressed="${c[s[3]]===q[0]}"></button>`).join('')}</div><p class="n">${(s[4].find(q=>q[0]===c[s[3]])||['',''])[1]}</p></section>`;
    const cur=s[3].find(q=>q[0]===c[s[0]]),bad=s[4]?.(c),ok=s[5]?.[c.wheel];if(ok&&ok.length<2)return'';return`<section><h2>${s[1]}</h2><div class="g">${s[3].map((q,j)=>ok&&!ok.includes(q[0])?'':`<button data-s="${i}" data-j="${j}" aria-pressed="${q===cur}">${q[1]}</button>`).join('')}</div>${bad?`<p class="n">${bad}</p>`:note(cur)}</section>`}).join('')}
  o.innerHTML=h;o.scrollTop=y;const s=same(c);$('sub').textContent=cmp?'Показываю как сейчас':s?`${s[1]}. ${s[2]}`:'Своя сборка';$('undo').disabled=!hist.length;$('undo').style.opacity=hist.length?1:.45}
$('n').addEventListener('click',e=>{const b=e.target.closest('[data-t]');if(!b)return;st.tab=b.dataset.t;keep();$('o').scrollTop=0;draw();const t=$('tab-'+st.tab);t.focus({preventScroll:true});$('n').scrollLeft=t.offsetLeft-$('n').clientWidth/2+t.offsetWidth/2});
$('o').addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.p){set({...PRESETS.find(p=>p[0]===d.p)[3]},'hero')}
  else if(d.c){const o={[d.c]:d.x};if(d.c==='brakeColor')o.brake='big';set(o,d.v)}
  else if(d.s){const s=TABS.find(t=>t[0]===st.tab)[2][d.s],q=s[3][d.j],o={[s[0]]:q[0]};if(s[0]==='lip'&&q[0]!=='none')o.front='gt';if(s[0]==='rlip'&&q[0])o.rear='gt';
    if(s[0]==='wide')o.track=q[0]==='none'?Math.min(st.c.track,.872):Math.max(st.c.track,.920);if(s[0]==='lip'&&q[0]!=='none'||s[0]==='rlip'&&q[0])o.track=st.c.track;
    if(s[0]==='susp')Object.assign(o,{now:{rideF:.012,rideR:.012},coil:{rideF:-.018,rideR:-.018},air:{rideF:-.045,rideR:-.045,camF:Math.min(st.c.camF,-3),camR:Math.min(st.c.camR,-3.5)}}[q[0]]);set(o,s[2]);$('o').querySelector(`[data-s="${d.s}"][data-j="${d.j}"]`)?.focus({preventScroll:true})}
  else if(b.id==='copy'){const t='Nissan Gloria Y33 1996, Gran Turismo\n'+items().map(i=>`${i[0]}: ${i[1]}${i[2]?`, ${i[2]}`:''}${i[3]?`\n${L[i[3]][1]}`:''}`).join('\n')+`\nИтого: ${items().sum}`;try{await navigator.clipboard.writeText(t);b.textContent='Скопировано'}catch{const a=document.createElement('textarea');a.value=t;a.rows=8;a.style.width='100%';b.replaceWith(a);a.select()}}});
let rs=null;$('o').addEventListener('input',e=>{const k=e.target.dataset.r;if(!k)return;if(rs!==k){rs=k;hist.push({...st.c});if(view!==e.target.dataset.v){moved=false;go(e.target.dataset.v)}}st.c[k]=+e.target.value;$('o-'+k).textContent=TABS[2][2].flatMap(s=>s[0]==='RANGE'?s[3]:[]).find(q=>q[0]===k)[5](st.c[k]);if(/^(ride|cam|track)/.test(k)){const c=eff(st.c);car.stance(c);prev={...prev,[k]:st.c[k]};r.shadowMap.needsUpdate=true;need()}else push()});
$('o').addEventListener('change',e=>{if(e.target.dataset.r){rs=null;keep();draw()}});
$('lights').onclick=()=>{st.lights=!st.lights;$('lights').setAttribute('aria-pressed',st.lights);keep();push()};
let sw=0;$('scene').onclick=async()=>{if(sw)return;sw=1;const k=Object.keys(SC);st.scene=k[(k.indexOf(st.scene)+1)%k.length];keep();try{await setScene(st.scene)}catch(e){$('scene').textContent=e.message}sw=0};
$('cmp').onclick=()=>{cmp=!cmp;$('cmp').setAttribute('aria-pressed',cmp);push();draw()};
$('undo').onclick=()=>{if(!hist.length)return;st.c=hist.pop();cmp=false;$('cmp').setAttribute('aria-pressed',false);keep();push();draw()};
cv.addEventListener('keydown',e=>{if(st.mode==='drive')return;const a={ArrowLeft:-.15,ArrowRight:.15}[e.key];if(!a)return;e.preventDefault();cam.position.sub(ctl.target).applyAxisAngle(new T.Vector3(0,1,0),a).add(ctl.target);need()});
// ---- photo mode: six real pictures, see day.js
const pc=$('pc'),pcx=pc.getContext('2d');let cut=0,drag=false,pics=null;
const ANG=[['3','Спереди сбоку'],['2','Спереди'],['7','Сбоку'],['4','Сзади сбоку'],['5','Сзади'],['n','Ночью, твоё фото']],SEE={front:['3','2','7','n'],side:['7','3','4','n'],wheel:['3','7','4','n'],rear:['4','5','7'],exh:['5','4'],hood:['3','2'],hero:['3','4','7','5','2','n']};
let turn=0;async function photo(){const my=++turn,v=st.ang,c=eff(st.c),t=setTimeout(()=>my===turn&&$('ph').classList.add('busy'),250);try{const[a,b]=[await DAY.picture(v,NOW),await DAY.picture(v,c)];if(my!==turn)return;pics=[a,b,v];paint()}finally{clearTimeout(t);if(my===turn)$('ph').classList.remove('busy')}
  for(const k of['3','4'])if(k!==v)DAY.warm(k)}
function paint(){if(!pics)return;const w=pc.clientWidth,h=pc.clientHeight;if(!w)return;const d=Math.min(devicePixelRatio,2),[a,b,v]=pics,W0=b.width,H0=b.height,M=DAY.info(v);pc.width=w*d;pc.height=h*d;const s=Math.max(w*d/W0,h*d/H0),x=(w*d-W0*s)*.5,f=innerWidth<=860?.40:.5,y=Math.min(0,Math.max(h*d-H0*s,h*d*f-M.cy*s));pcx.imageSmoothingQuality='high';pcx.setTransform(s,0,0,s,x,y);pcx.drawImage(b,0,0);
  if(cut>0){pcx.save();pcx.beginPath();pcx.rect(0,0,(cut*w*d-x)/s,H0);pcx.clip();pcx.drawImage(a,0,0);pcx.restore()}pcx.setTransform(d,0,0,d,0,0);const e=Math.max(2,cut*w),Y=h*(innerWidth<=860?.42:.27),k=Math.max(22,e);if(a!==b){pcx.fillStyle='#fff';pcx.fillRect(e-1,0,2,h);pcx.beginPath();pcx.arc(k,Y,20,0,7);pcx.fill();pcx.strokeStyle='#111';pcx.lineWidth=2;pcx.beginPath();for(const q of[-1,1]){pcx.moveTo(k+q*4,Y-6);pcx.lineTo(k+q*10,Y);pcx.lineTo(k+q*4,Y+6)}pcx.stroke()}}
const mv=e=>{const r=pc.getBoundingClientRect();cut=Math.min(.98,Math.max(0,(e.clientX-r.left)/r.width));paint()};
pc.addEventListener('pointerdown',e=>{drag=true;try{pc.setPointerCapture(e.pointerId)}catch{}mv(e)});pc.addEventListener('pointermove',e=>drag&&mv(e));for(const k of['pointerup','pointercancel'])pc.addEventListener(k,()=>drag=false);
pc.addEventListener('keydown',e=>{const a={ArrowLeft:-.05,ArrowRight:.05}[e.key];if(a){e.preventDefault();cut=Math.min(.98,Math.max(0,cut+a));paint()}});
function caption(){const c=eff(st.c),off=[],n=st.ang==='n';for(const[k,t,ok]of[['susp','посадка'],['optic','линзы в фарах',v=>v!=='lens'],['tail','кристальные фонари',v=>v!=='crystal'],['hoodsp','накладка на капот'],['tint','тонировка']])if(c[k]!==NOW[k]&&!(ok&&ok(c[k])))off.push(t);if(n)for(const[k,t]of[['color','цвет'],['wide','расширители'],['spoiler','спойлер']])if(c[k]!==NOW[k])off.push(t);
  $('cap').textContent='Тяни белую линию: слева сейчас, справа с деталями.'+(off.length?` Только в 3D: ${off.join(', ')}.`:'')}
function angle(v){st.ang=v;for(const b of document.querySelectorAll('#an button')){const on=b.dataset.a===v;b.setAttribute('aria-pressed',on);if(on)$('an').scrollTo({left:b.offsetLeft-$('an').clientWidth/2+b.offsetWidth/2,behavior:calm?'auto':'smooth'})}caption();photo().catch(e=>$('cap').textContent=e.message)}
function show(h,o){if(st.mode!=='photo')return;const L=SEE[h]||SEE.hero;if(!L.includes(st.ang)||st.ang==='n'&&h==='hero'&&o?.color!==NOW.color)st.ang=L[0]}
function mode(m){st.mode=m;$('v').dataset.m=m;for(const b of document.querySelectorAll('#m button'))b.setAttribute('aria-pressed',b.dataset.m===m);if(m!=='drive'&&DR?.live)unride();if(m==='photo')angle(st.ang);else if(m==='3d'){boot3d();size()}else return ride()}
$('an').innerHTML=ANG.map(([k,t])=>`<button data-a="${k}">${t}</button>`).join('');$('an').addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b){angle(b.dataset.a);keep()}});
$('m').addEventListener('click',e=>{const b=e.target.closest('[data-m]');if(b){mode(b.dataset.m);keep()}});const po=new ResizeObserver(paint);po.observe(pc);
// ---- the drive: world and physics in drive.js, its screens in menu.js
let dgot=0,UI=null;const dseen=()=>{dgot++;$('bar').style.width=dgot/16*100+'%';$('lt').textContent='Дорога и лес'};
const coarse=matchMedia('(pointer:coarse)').matches,low=coarse||(navigator.hardwareConcurrency||8)<=4;
function dsize(){UI?.size()}
function ride(){return riding??=(async()=>{try{await boot3d();if(!live)throw new Error('машина не загрузилась');await busy;$('lh').textContent='Выезжаем';if(!DR){$('bar').style.width='0';$('lt').textContent='Дорога и лес';$('load').classList.remove('off');const[m,u]=await Promise.all([import('./drive.js'),import('./menu.js')]);DR=await m.makeDrive(r,car,dseen,low);UI=u.makeUI({D:DR,r,cv,st,keep,low,coarse,exit(){mode('3d');keep();moved=false;go('hero',true)},name:()=>same(st.c)?.[1]||'Своя сборка'})}
  if(st.mode!=='drive')return;document.body.dataset.drive=1;ctl.enabled=false;stage.visible=false;DR.enter(eff(st.c));await UI.open();$('load').classList.add('off')}
  catch(e){console.error(e);$('load').classList.add('off');UI?.close();delete document.body.dataset.drive;mode('photo');$('cap').textContent='Поехать не получилось: '+e.message}finally{riding=null;$('lh').textContent='Загружаю машину'}})()}
function unride(){UI.close();DR.leave();delete document.body.dataset.drive;ctl.enabled=true;stage.visible=true;prev={...prev,lights:null};r.shadowMap.autoUpdate=false;car.light(st.lights);beam();r.shadowMap.needsUpdate=true;push();need()}
$('go').onclick=()=>mode('drive');
// ---- start
$('lights').setAttribute('aria-pressed',st.lights);draw();ro.observe(cv);size();go('hero',true);
let got=0;const seen=n=>{got+=n;$('bar').style.width=Math.min(100,got/8.4e6*100)+'%';$('lt').textContent=(got/1e6).toFixed(1).replace('.',',')+' МБ из 8'};
// the 3D car loads only when it is asked for
function boot3d(){return booting??=(async()=>{$('load').classList.remove('off');try{await manifest();const c=eff(st.c);await Promise.all(['body','misc','wheels','f_'+c.front,'r_'+c.rear,'s_'+c.side].map(f=>file(f,seen)));await car.base();await setScene(st.scene);live=true;await push();size();go('hero',true);$('load').classList.add('off');requestAnimationFrame(loop)}catch(e){console.error(e);booting=null;$('load').classList.add('off');mode('photo');$('cap').textContent='3D не загрузилось, проверь интернет: '+e.message}})()}
document.fonts?.load?.('700 40px "Sofia Sans Extra Condensed"').then(()=>car.plateMat&&0).catch(()=>{});
if(!['photo','3d'].includes(st.mode))st.mode='photo';if(!ANG.some(a=>a[0]===st.ang))st.ang='3';mode(st.mode);(st.mode==='3d'?booting:photo()).catch(e=>$('cap').textContent=e.message).finally(()=>{$('load').classList.add('off');window.ready=1});
window.__car=car;window.__app={st,mode,get D(){return DR},get UI(){return UI},eff};window.__T=T;
window.__cam=async(q,o)=>{Object.assign(st.c,{rideF:q[8]+q[9]*1.4,rideR:q[8]-q[9]*1.4,camF:-1,camR:-1.5,color:'#e9e9e4',lights:false},o);st.lights=false;await push();size();const p=new T.Vector3(q[0],q[2],-q[1]),t=new T.Vector3(q[3],q[5],-q[4]);cam.up.set(0,1,0);cam.position.copy(p);cam.lookAt(t);cam.rotateZ(-q[7]);cam.fov=2*Math.atan(450/q[6])*180/Math.PI;cam.aspect=.75;cam.updateProjectionMatrix();r.shadowMap.needsUpdate=true;r.render(sc,cam)};
window.__v=async(v,o,fov)=>{if(Array.isArray(v)){VW.free=v;v='free'}if(o)Object.assign(st.c,o);size();go(v,true);moved=true;if(fov){cam.position.set(...VW.free[0]);ctl.target.set(...VW.free[1]);cam.fov=fov;cam.updateProjectionMatrix();ctl.update()}await push();r.render(sc,cam);dirty=0};
