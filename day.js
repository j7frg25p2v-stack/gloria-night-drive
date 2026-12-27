// Photo views: a real daylight picture is re-lit for the chosen paint, parts are pre-rendered layers.
// Every paint pixel keeps three numbers: light on the white car (the photo itself), clear-coat reflection, metallic light.
const TAU=x=>x<=.0031308?x*12.92:1.055*x**(1/2.4)-.055,LIN=new Float32Array(256),SQ=new Float32Array(256),ENC=new Uint8ClampedArray(4097);
for(let i=0;i<256;i++){const v=i/255;LIN[i]=v<=.04045?v/12.92:((v+.055)/1.055)**2.4;SQ[i]=v*v*1.5}for(let i=0;i<=4096;i++)ENC[i]=Math.round(TAU(i/4096)*255);
const FIN={metal:[0,1,.88],gloss:[1,0,1],pearl:[.75,.35,1],satin:[.5,.5,.35],matte:[1,0,.12]},WH=[.70,.735,.72];
let meta=null;const cache=new Map(),D='day/';
// layers of one view travel together: day/<view>.json = {name: base64 webp}
const packs={},pack=v=>packs[v]??=fetch(`${D}${v}.json`).then(r=>{if(!r.ok)throw new Error('Не загрузились детали');return r.json()}).catch(e=>{delete packs[v];throw e});
const blob=t=>{const q=atob(t),o=new Uint8Array(q.length);for(let i=0;i<q.length;i++)o[i]=q.charCodeAt(i);return URL.createObjectURL(new Blob([o],{type:'image/webp'}))};
const load=u=>{if(!cache.has(u))cache.set(u,(async()=>{const m=/^(.)_(.*)\.webp$/.exec(u),src=m?blob((await pack(m[1]))[u.slice(0,-5)]):D+u;return new Promise((y,n)=>{const i=new Image();i.onload=()=>{if(m)URL.revokeObjectURL(src);y(i)};i.onerror=()=>n(new Error('Не загрузилось фото'));i.src=src})})().catch(e=>{cache.delete(u);throw e}));return cache.get(u)};
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const px=(im,w,h)=>{const c=cv(w,h),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0,w,h);return g.getImageData(0,0,w,h)};
export async function ready(){return meta??=await(await fetch(D+'meta.json')).json()}
// recolour one tile: img = RGBA ImageData, map = [S|M|K] stacked
function shade(d,map,w,h,V,hex,fin){const n=w*h,p=d.data,m=map.data,[kd,km,co]=FIN[fin],c=[1,3,5].map(i=>{const v=parseInt(hex.slice(i,i+2),16);return LIN[v]}),A=c.map((v,i)=>v*(1+.62*km)*(kd+.40*km)/WH[i]),B=c.map((v,i)=>v*(1+.62*km)*km*V.gt[i]),T=V.T;
  for(let i=0,j=0;i<n;i++,j+=4){const k=m[j+n*8]/255;if(k<.004)continue;const S=SQ[m[j]],M=SQ[m[j+n*4]];for(let q=0;q<3;q++){const s=S*T[q];let v=Math.max(LIN[p[j+q]]-s*.75,0)*A[q]+M*B[q]+s*co;v=v>1?1:v;p[j+q]=p[j+q]*(1-k)+ENC[v*4096|0]*k}}return d}
const done=new Map();const memo=async(k,f)=>{if(!done.has(k)){if(done.size>90){const o=done.keys().next().value;done.delete(o)}done.set(k,f())}return done.get(k)};
async function tile(v,name,hex,fin){const V=meta[v],e=V.p[name],[x0,y0,x1,y1]=e.b,w=x1-x0,h=y1-y0,white=hex==='#e9e9e4'&&fin!=='satin'&&fin!=='matte';if(!e.m||white)return load(`${v}_${name}.webp`);
  return memo(`${v}|${name}|${hex}|${fin}`,async()=>{const[a,b]=await Promise.all([load(`${v}_${name}.webp`),load(`${v}_${name}_m.webp`)]),c=cv(w,h);c.getContext('2d').putImageData(shade(px(a,w,h),px(b,w,h*3),w,h,V,hex,fin),0,0);return c})}
async function base(v,hex,fin){const V=meta[v],im=await load(v+'.jpg');if(!V.m||hex==='#e9e9e4'&&fin!=='satin'&&fin!=='matte')return im;return memo(`${v}||${hex}|${fin}`,async()=>{const b=await load(v+'_m.webp'),[x0,y0,x1,y1]=V.m,w=x1-x0,h=y1-y0,C=V.crop,c=cv(C[2]-C[0],C[3]-C[1]),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);const d=g.getImageData(x0-C[0],y0-C[1],w,h);g.putImageData(shade(d,px(b,w,h*3),w,h,V,hex,fin),x0-C[0],y0-C[1]);return c})}
// which layers a configuration needs, back to front
const W5={five:'w_five',mesh:'w_ssr',six:'w_te',fin:'w_xv'},EX={stock:'e_stock',kbw:'e_kbw',oval:'e_oval',twin:'e_twin',ti:'e_ti'},FR={gt:'f_gt',kb:'f_kb',jp:'f_jp'},SD={gt:'s_gt',kb:'s_kb',jp:'s_jp',us:'s_us'},RR={gt:'r_gt',kb:'r_kb',jp:'r_jp'};
function stack(v,c){const P=meta[v].p,L=[],own=c.wheel==='five'?c.rim==='black'?'w_five':c.rim==='silverlip'?'w_own':'w_five_'+c.rim:c.wheel==='fin'&&c.rim!=='silverlip'?'w_xv_'+c.rim:W5[c.wheel];
  L.push(own,EX[c.exhaust],c.side==='eu'&&'s_eu',SD[c.side],c.blade&&'blade',RR[c.rear],c.rlip&&'r_us','grille',c.front==='eu'&&'f_eu',FR[c.front],c.lip!=='none'&&'f_us',c.wide!=='none'&&'wide',{kb:'sp_kb',jp:'sp_jp',gt:'sp_gt'}[c.spoiler],c.roof!=='none'&&'roof',c.optic==='smoke'&&'o_smoke',c.optic==='yellow'&&'o_yellow',c.tail==='smoke'&&'t_smoke');return L.filter(n=>n&&P[n])}
const prev=new Map();
export async function picture(v,c){await ready();const V=meta[v],C=V.crop,L=stack(v,c),key=JSON.stringify([v,c.color,c.finish,L]);if(prev.has(key))return prev.get(key);
  const[b,...t]=await Promise.all([base(v,c.color,c.finish),...L.map(n=>tile(v,n,n==='wide'&&c.wide!=='paint'?'#e9e9e4':c.color,n==='wide'&&c.wide!=='paint'?'gloss':c.finish)),...L.map(n=>V.p[n].c?load(`${v}_${n}_c.webp`):null)]),o=cv(C[2]-C[0],C[3]-C[1]),g=o.getContext('2d');g.drawImage(b,0,0);
  L.forEach((n,i)=>{const e=V.p[n];if(e.c)g.drawImage(t[L.length+i],e.c[0]-C[0],e.c[1]-C[1])});L.forEach((n,i)=>{const e=V.p[n];g.drawImage(t[i],e.b[0]-C[0],e.b[1]-C[1])});if(prev.size>14)prev.delete(prev.keys().next().value);prev.set(key,o);return o}
export const info=v=>{const V=meta[v];return{cy:V.cy??(V.m[1]+V.m[3])/2-V.crop[1]}};
export function warm(v){if(meta?.[v]){load(v+'.jpg').catch(()=>{});if(meta[v].m)load(v+'_m.webp').catch(()=>{})}}
