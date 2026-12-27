// Gloria Y33: loads part files, builds wheels, lamps, exhaust; applies a config object
import * as T from 'three';
import * as X from './tex.js';
const HUB=.318, AX=1.4;
let M=null; const files={}, geos={};
export async function manifest(){M=await(await fetch('parts/manifest.json')).json()}
export function file(f,onb){return files[f]??=(async()=>{const r=await fetch(`parts/${f}.json`);if(!r.ok)throw new Error(f+' '+r.status);const rd=r.body.getReader(),ch=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);n+=value.length;onb?.(value.length)}const o=new Uint8Array(n);let p=0;for(const c of ch){o.set(c,p);p+=c.length}return unb64(o)})().catch(e=>{delete files[f];throw e})}
// part files are {"b64":"..."}: 8 bytes of wrapper in front, 2 behind
function unb64(u){let e=u.length-1;while(u[e]!==34)e--;const s=new TextDecoder().decode(u.subarray(8,e));if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s).buffer;const t=atob(s),o=new Uint8Array(t.length);for(let i=0;i<t.length;i++)o[i]=t.charCodeAt(i);return o.buffer}
const UV={front:(x,y,z)=>[Math.abs(y)+Math.max(0,2.13-x),z],rear:(x,y,z)=>[Math.abs(y)+Math.max(0,x+2.43),z],top:(x,y)=>[x,y],side:(x,y,z)=>[x,z],back:(x,y,z)=>[y,z]};
async function geo(n,uv){const k=n+(uv||'');if(geos[k])return geos[k];const d=M[n],b=await file(d.f);const g=new T.BufferGeometry();
  const ps=new T.InterleavedBuffer(new Uint16Array(b,d.o,d.v*6),6),ns=new T.InterleavedBuffer(new Int16Array(b,d.o,d.v*6),6);
  g.setAttribute('position',new T.InterleavedBufferAttribute(ps,3,0,true));g.setAttribute('normal',new T.InterleavedBufferAttribute(ns,3,3,true));
  const io=d.o+d.v*12;g.setIndex(new T.BufferAttribute(d.v>65535?new Uint32Array(b,io,d.t*3):new Uint16Array(b,io,d.t*3),1));
  if(uv){const u=new Float32Array(d.v*2),f=UV[uv],p=ps.array;for(let i=0;i<d.v;i++){const q=j=>p[i*6+j]/65535*d.s+d.lo[j];const r=f(q(0),q(1),q(2));u[i*2]=r[0];u[i*2+1]=r[1]}g.setAttribute('uv',new T.BufferAttribute(u,2))}
  g.userData.shared=true;return geos[k]=g}
export async function part(n,mat,{uv,mirror=true,cast=true,name}={}){const g=await geo(n,uv),d=M[n],o=new T.Group();o.name=name||n;for(const s of mirror==='R'?[-1]:mirror?[1,-1]:[1]){const m=new T.Mesh(g,mat);m.scale.set(d.s,d.s*s,d.s);m.position.set(d.lo[0],d.lo[1]*s,d.lo[2]);m.castShadow=cast;m.receiveShadow=true;o.add(m)}return o}
const P=(c,o={})=>new T.MeshPhysicalMaterial({color:c,...o}), S=(c,o={})=>new T.MeshStandardMaterial({color:c,...o});
const uvm=(t,s0,s1,z0,z1)=>{t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.repeat.set(1/(s1-s0),1/(z1-z0));t.offset.set(-s0/(s1-s0),-z0/(z1-z0));return t};
const lathe=(pts,seg=64)=>{const g=new T.LatheGeometry(pts.map(p=>new T.Vector2(p[0],p[1])),seg);return g}; // axis = y
const bow=(y,a=.168,p=2.9)=>a*(Math.abs(y)/.8)**p, Xf=(y,z)=>2.183-bow(y)-(z-.6)*.09;

// damage: every blow is a dent (where, how wide, which way and how deep); metal, glass and plastic all follow it in the vertex shader
// plastic does not fold: it is cut in advance into uneven cells; a blow cracks it along their borders and knocks cells out
const SHD=new Uint8Array(64*64*4);{let s=77031;for(let i=0;i<SHD.length;i++){s=(Math.imul(s,1664525)+1013904223)|0;SHD[i]=s>>>21&255}}
const SHT=new T.DataTexture(SHD,64,64,T.RGBAFormat);SHT.needsUpdate=true;export const SHARD=SHD;
export const ND=10,DU={shT:{value:SHT},hF:{value:new T.Matrix4()},hR:{value:new T.Matrix4()},lampK:{value:new T.Vector2(1,1)},nD:{value:0},dA:{value:Array.from({length:ND},()=>new T.Vector4())},dB:{value:Array.from({length:ND},()=>new T.Vector4())},dInv:{value:new T.Matrix4()},dFwd:{value:new T.Matrix4()},scrL:{value:new T.Vector4()},scrR:{value:new T.Vector4()},scrL2:{value:new T.Vector4()},scrR2:{value:new T.Vector4()},dirt:{value:0},scrT:{value:null},tailK:{value:new T.Vector2(1,1)},crackT:{value:null},crack:{value:new T.Vector4()}};
const DGL=`uniform int nD;uniform vec4 dA[${ND}],dB[${ND}];uniform mat4 dInv,dFwd;varying vec3 vPb;varying float vDm;
float dh(vec3 p){return .6*sin(p.x*6.1+sin(p.z*5.3+p.y*3.)*1.2)+.4*sin(p.y*7.3+p.z*4.7+p.x*2.);}
// sheet metal: a smooth push plus a few sharp folds across the line of the blow, the way a fender or a hood gives in
vec3 dent(vec3 p,out float am){vec3 o=vec3(0.);am=0.;vec3 fv=vec3(0.,smoothstep(.56,.84,abs(p.y))*sign(p.y),smoothstep(.50,.74,p.z)+.05);fv/=max(length(fv),.3);for(int i=0;i<${ND};i++){if(i>=nD)break;vec3 q=p-dA[i].xyz;float r=dA[i].w,d=dot(q,q)/(r*r);if(d<1.){float w=(1.-d)*(1.-d),L=length(dB[i].xyz),n=dh(p+dB[i].w);vec3 D=dB[i].xyz/max(L,1e-4);float s=dot(q,D)/.245+.40*n+dB[i].w,t=abs(fract(s)-.5)*2.;t=mix(t,t*t*(3.-2.*t),.70);o+=dB[i].xyz*w*(.94+.13*n)+fv*L*.23*(t-.42)*w*smoothstep(.02,.10,L)*(1.-w*.45);am=max(am,w*min(1.,L*6.));}}return o;}`;
const SGL=`uniform sampler2D shT;uniform mat4 hF,hR;
vec4 shN(vec3 p,float k,out vec3 c,out float e){p=(p+.009*sin(p.yzx*47.+vec3(0.,2.,4.))+.004*sin(p.zxy*131.))*k;vec3 g=floor(p/.17);float a=9.,b=9.;vec4 o=vec4(.5);for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){vec3 h=g+vec3(x,y,z);ivec3 i=(ivec3(h)+ivec3(16,8,1))&ivec3(31,15,7);vec4 t=texelFetch(shT,ivec2(i.x|((i.y&1)<<5),(i.y>>1)|(i.z<<3)),0);vec3 s=(h+.5+(t.xyz-.5)*.8)*.17;float d=distance(p,s);if(d<a){b=a;a=d;c=s/k;o=t;}else b=min(b,d);}e=(b-a)/k;return o;}
float brk(vec3 c){float m=0.;for(int i=0;i<${ND};i++){if(i>=nD)break;vec3 q=c-dA[i].xyz;float d=dot(q,q)/(dA[i].w*dA[i].w);if(d<1.)m=max(m,(1.-d)*length(dB[i].xyz));}return m;}
bool nearD(vec3 p){for(int i=0;i<${ND};i++){if(i>=nD)break;vec3 q=p-dA[i].xyz;float r=dA[i].w+.22;if(dot(q,q)<r*r)return true;}return false;}
vec3 rest(vec3 p){return p.x>1.72?(hF*vec4(p,1.)).xyz:p.x<-1.72?(hR*vec4(p,1.)).xyz:p;}`;
const PGL=`vec3 push(vec3 p,out float am){vec3 o=vec3(0.);am=0.;for(int i=0;i<${ND};i++){if(i>=nD)break;vec3 q=p-dA[i].xyz;float d=dot(q,q)/(dA[i].w*dA[i].w);if(d<1.){float w=(1.-d)*(1.-d);o+=dB[i].xyz*w;am=max(am,w*min(1.,length(dB[i].xyz)*6.));}}return o;}
// lamps are hard: a lamp moves and turns as one piece
bool lampC(vec3 p,out vec3 c){float s=p.y<0.?-1.:1.,y=abs(p.y);if(p.x<-2.2&&p.z>.60&&p.z<.92&&y>.34){c=vec3(-2.46,s*.66,.76);return true;}if(p.x>1.9&&p.z>.55&&p.z<.76&&y>.335&&y<1.){c=vec3(2.13,s*.58,.65);return true;}if(p.x>1.9&&p.z<.45&&y>.38){c=vec3(2.16,s*.62,.34);return true;}return false;}
vec3 stiff(vec3 p,vec3 c,out vec3 w){float a;vec3 D=push(c,a);const float h=.16;w=vec3(0.,clamp((push(c+vec3(0.,0.,h),a).x-push(c-vec3(0.,0.,h),a).x)/(2.*h),-.3,.3),-clamp((push(c+vec3(0.,h,0.),a).x-push(c-vec3(0.,h,0.),a).x)/(2.*h),-.3,.3));return D+cross(w,p-c);}`;
const NB='vec3 nb=normalize(mat3(dInv)*(transpose(mat3(viewMatrix))*vNormal));',NV='vNormal=normalize(mat3(viewMatrix)*(mat3(dFwd)*nb));',PUT='vWp=(dFwd*vec4(pb+D0,1.)).xyz;mvPosition=viewMatrix*vec4(vWp,1.);gl_Position=projectionMatrix*mvPosition;vViewPosition=-mvPosition.xyz;';
// three ways to answer a blow: plastic shards, a hard lamp, folded sheet metal
const PLAST=`vec3 P0=rest(pb);vPb=P0;if(nearD(P0)){vec3 D0=push(P0,am),c0;float e0;vDm=am;${NB}vec4 t0=shN(P0,1.,c0,e0);float b0=brk(c0);if(b0>.045+.075*t0.w){vec3 ax=normalize(t0.xyz-.5+1e-3);float an=(t0.w-.5)*min(1.,b0*4.)*.42;D0=push(c0,a2)+cross(ax,P0-c0)*an;nb=normalize(nb+cross(ax,nb)*an);}else{vec3 t1=normalize(abs(nb.z)<.9?cross(nb,vec3(0.,0.,1.)):cross(nb,vec3(1.,0.,0.))),t2=cross(nb,t1),A=t1*.012+push(P0+t1*.012,a2)-D0,B=t2*.012+push(P0+t2*.012,a2)-D0,nn=cross(A,B);nb=normalize(dot(nn,nb)<0.?-nn:nn);}${NV}`;
const LAMP=`vec3 c0,w0,D0;if(lampC(pb,c0)){D0=stiff(pb,c0,w0);am=0.;\n#ifndef FLAT_SHADED\n${NB}nb+=cross(w0,nb);${NV}\n#endif\n${PUT}}else D0=dent(pb,am);if(am>.0005){`,METAL='vec3 D0=dent(pb,am);if(am>.0005){';
// light that belongs to the drive: evening sun falling through the trees in stripes, street lamps at night
export const CU={drv:{value:0},cNoise:{value:null},cSun:{value:new T.Vector2(1,0)},cOpen:{value:0},cL0:{value:new T.Vector4(0,-1e3,0,0)},cL1:{value:new T.Vector4(0,-1e3,0,0)}};
const CGL=`uniform float drv,cOpen;uniform sampler2D cNoise;uniform vec2 cSun;uniform vec4 cL0,cL1;
float cSunlit(vec2 w){float p=-w.x*cSun.y+w.y*cSun.x,q=w.x*cSun.x+w.y*cSun.y;float n=texture2D(cNoise,vec2(p/70.,q/900.)).r*.62+texture2D(cNoise,vec2(p/21.,q/420.)).g*.38;return mix(smoothstep(.50,.60,n)*.92+.03,1.,cOpen);}
vec3 cLamp(vec4 l,vec3 w,vec3 n,vec3 v,vec3 dif,float gl){vec3 d=l.xyz-w;float r=dot(d,d);d*=inversesqrt(r);float e=l.w*105./(20.+r)*smoothstep(.0,.35,d.y);vec3 h=normalize(d+v);return vec3(1.,.86,.66)*e*(dif*max(dot(n,d),0.)*.55+gl*pow(max(dot(n,h),0.),260.)*2.4);}`;
// cheap contact occlusion: surfaces that are low or face the ground see less light and reflection
export const occ=(m,shell,cabin,rigid,glass,tail,plast)=>{const lamp=!shell&&!cabin&&!rigid&&!glass&&!plast;m.customProgramCacheKey=()=>`car${shell?1:0}${cabin?1:0}${rigid?1:0}${glass?1:0}${tail?1:0}${plast?1:0}`;m.onBeforeCompile=s=>{Object.assign(s.uniforms,CU,DU);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;\n'+(rigid?'':DGL+(plast?SGL:'')+(plast||lamp?PGL:''))).replace('#include <project_vertex>','#include <project_vertex>\nvec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nvWp=(modelMatrix*wq).xyz;'+(rigid?'':`\nvPb=vec3(0.);vDm=0.;if(nD>0){vec3 pb=(dInv*vec4(vWp,1.)).xyz;vPb=pb;float am,a2;`+(plast?PLAST:(lamp?LAMP:METAL)+`vDm=am;\n#ifndef FLAT_SHADED\nvec3 nb=normalize(mat3(dInv)*(transpose(mat3(viewMatrix))*vNormal)),t1=normalize(abs(nb.z)<.9?cross(nb,vec3(0.,0.,1.)):cross(nb,vec3(1.,0.,0.))),t2=cross(nb,t1);vec3 A=t1*.012+dent(pb+t1*.012,a2)-D0,B=t2*.012+dent(pb+t2*.012,a2)-D0,nn=cross(A,B);if(dot(nn,nb)<0.)nn=-nn;vNormal=normalize(mat3(viewMatrix)*(mat3(dFwd)*normalize(nn)));\n#endif\n`)+`vWp=(dFwd*vec4(pb+D0,1.)).xyz;mvPosition=viewMatrix*vec4(vWp,1.);gl_Position=projectionMatrix*mvPosition;vViewPosition=-mvPosition.xyz;}}`));
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;\n'+(rigid?'':`varying vec3 vPb;varying float vDm;uniform int nD;uniform vec4 scrL,scrR,scrL2,scrR2,crack;uniform float dirt;uniform vec2 tailK,lampK;uniform sampler2D crackT,scrT;float bare=0.,dull=0.;`+(plast||tail?`uniform vec4 dA[${ND}],dB[${ND}];`+SGL:''))+CGL).replace('#include <aomap_fragment>',`#include <aomap_fragment>
{float ny=inverseTransformDirection(normal,viewMatrix).y;float hgt=smoothstep(.02,.62,vWp.y);float o=mix(mix(.18,.66,hgt),1.,smoothstep(-.75,.25,ny))*mix(.55,1.,smoothstep(.0,.40,vWp.y));reflectedLight.indirectDiffuse*=o;vec3 rv=inverseTransformDirection(reflect(-geometryViewDir,normal),viewMatrix);float under=smoothstep(.05,-.55,rv.y)*(1.-smoothstep(.15,.95,vWp.y));float so=mix(1.,.72,under)*mix(.65,1.,o);${cabin?'o*=.34;so*=.3;reflectedLight.directDiffuse*=.3;reflectedLight.directSpecular*=.2;':''}${shell?'if(!gl_FrontFacing){o*=.10;so*=.03;}':''}reflectedLight.indirectSpecular*=so;
#ifdef USE_CLEARCOAT
clearcoatSpecularIndirect*=so;
#endif
if(drv>.5){float sl=drv<1.5?cSunlit(vWp.xz):1.;reflectedLight.directDiffuse*=sl;reflectedLight.directSpecular*=sl;
#ifdef USE_CLEARCOAT
clearcoatSpecularDirect*=sl;
#endif
if(drv>1.5){vec3 nw=inverseTransformDirection(normal,viewMatrix),vw=normalize(cameraPosition-vWp);float gl=smoothstep(.6,.05,roughnessFactor);
#ifdef USE_CLEARCOAT
gl=max(gl,clearcoat);
#endif
reflectedLight.directDiffuse+=(cLamp(cL0,vWp,nw,vw,diffuseColor.rgb,gl)+cLamp(cL1,vWp,nw,vw,diffuseColor.rgb,gl))*${cabin?'.15':'o'};}}
}`).replace('#include <map_fragment>',`#include <map_fragment>\n`+(plast&&rigid?'if(!gl_FrontFacing)diffuseColor.rgb=vec3(.022);':'')+(shell?`if(nD>0||dirt>0.){vec3 p=vPb;float k=clamp((p.x+2.6)/4.95,0.,.9999)*8.;vec4 a=p.y>0.?scrL:scrR,b=p.y>0.?scrL2:scrR2;float i=floor(k),f=smoothstep(0.,1.,fract(k));float s0=i<4.?a[int(i)]:b[int(i)-4],i1=min(i+1.,7.),s1=i1<4.?a[int(i1)]:b[int(i1)-4];
// where the rail rubs: two ridges, only on the outer skin; where it struck: the middle of the dent
float side=smoothstep(.66,.82,abs(p.y)),band=.10+.90*max(exp(-pow((p.z-.47)/.052,2.)),exp(-pow((p.z-.68)/.055,2.)));band*=smoothstep(.34,.40,p.z)*(1.-smoothstep(.76,.84,p.z));float s=mix(s0,s1,f)*side*band,h=smoothstep(.45,1.,vDm);float end=smoothstep(2.0,2.12,abs(p.x))*(1.-smoothstep(.70,.80,abs(p.y)));s=max(s,h*.62*smoothstep(.30,.42,p.z)*(1.-smoothstep(.80,.92,p.z)));
vec2 q=vec2(mix(p.x,p.y*sign(p.x)+p.x*.2,end)*.4+(p.y>0.?.37:.0),(p.z-.36)/.5);vec3 t=texture2D(scrT,q).rgb;
float ln=smoothstep(1.02-s,1.16-s,t.r),chip=smoothstep(1.06-s*.72,1.12-s*.72,t.b),sm=t.g*smoothstep(.30,1.,s);bare=max(ln,chip);dull=max(sm*.9,ln);
vec3 base=diffuseColor.rgb;diffuseColor.rgb=mix(base,vec3(.27,.275,.28),sm*.42);vec3 deep=${plast?'mix(vec3(.05),vec3(.16),t.g)':'mix(vec3(.30,.305,.31),vec3(.50,.505,.51),t.g)'};diffuseColor.rgb=mix(diffuseColor.rgb,mix(base*1.7+.035,deep,smoothstep(.25,.75,ln*(.45+s))),ln*.85);diffuseColor.rgb=mix(diffuseColor.rgb,${plast?'vec3(.045)':'vec3(.36,.355,.345)'},chip);}`:'')+(plast&&!rigid?`if(nD>0&&nearD(vPb)){vec3 c;float e;vec4 t=shN(vPb,1.,c,e);float b=brk(c);if(b>.165+.20*t.w)discard;float k=smoothstep(.045+.075*t.w,.05+.075*t.w,b);if(k>0.){float wd=(.003+.036*b)*(.35+1.3*texture2D(scrT,vPb.yz*2.3+vPb.x*1.7).g),raw=k*(1.-smoothstep(wd*.75,wd,e)),gap=k*(1.-smoothstep(.0016,.0042,e));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.050,.050,.052),raw);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.004),gap);bare=max(bare,raw);dull=max(dull,raw);}}`:'')+(glass?`if(crack.w>0.){vec2 q=vec2(vPb.y,vPb.x)-crack.xy;float r=length(q);float ck=texture2D(crackT,q*.62+.5).r*(1.-smoothstep(crack.w*.75,crack.w,r))*step(.1,vPb.x);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.75,.80,.82),ck);diffuseColor.a=max(diffuseColor.a,ck*.85);}`:'')).replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>'+(tail?`\n{vec2 K=vPb.x<0.?tailK:lampK;float k=nD>0?(vPb.y>0.?K.x:K.y):1.;if(k<.9){vec3 c;float e;vec4 t=shN(vPb+vec3(.31,.13,.07),3.1,c,e);float hole=k<.4?step(t.w,.56):0.,ln=1.-smoothstep(.0006,.0019,e);vec3 hs=mix(vec3(.012),vec3(.085,.082,.080),smoothstep(.2,1.,texture2D(scrT,vPb.yz*vec2(3.,1.3)).g))*(vPb.x<0.?vec3(1.,.55,.5):vec3(1.));totalEmissiveRadiance*=k<.4?0.:.85;diffuseColor.rgb=mix(diffuseColor.rgb*(k<.4?.62:1.),hs,hole);diffuseColor.rgb=mix(diffuseColor.rgb,vPb.x<0.?vec3(.62,.30,.28):vec3(.72),ln*(1.-hole*.35));bare=max(hole,ln*.6);}}`:'')).replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>'+(tail?'\nmaterial.roughness=mix(material.roughness,.8,bare);\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat*=1.-bare;\n#endif\n':'')+(plast&&rigid?'\nif(!gl_FrontFacing){material.roughness=.7;\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat=0.;\n#endif\n}':'')+(shell?'\nmaterial.roughness=mix(material.roughness,.55,max(bare,dull*.8));\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat*=1.-max(bare,dull*.75);material.clearcoatRoughness=mix(material.clearcoatRoughness,.28,dull);\n#endif\n':'')).replace('#include <dithering_fragment>','#include <dithering_fragment>\n#ifdef OPAQUE\nif(drv>.5)gl_FragColor.a=0.;\n#endif')};return m};
export class Car{
  constructor(){
    this.root=new T.Group();this.root.rotation.x=-Math.PI/2;this.body=new T.Group();this.root.add(this.body);this.wheels=new T.Group();this.root.add(this.wheels);this.slots={};
    const cb=X.carbon();cb.repeat.set(26,26);const hx=X.hex();for(const t of[hx.a,hx.b])t.repeat.set(1/.022,1/.038);
    this.m={paint:P(0x1a2230,{metalness:.7,roughness:.36,clearcoat:1,clearcoatRoughness:.035,side:T.DoubleSide}),
      hood:P(0x1a2230,{metalness:.7,roughness:.36,clearcoat:1,clearcoatRoughness:.035,side:T.DoubleSide}),trunk:P(0x1a2230,{metalness:.7,roughness:.36,clearcoat:1,clearcoatRoughness:.035,side:T.DoubleSide}),
      carbon:P(0xffffff,{map:cb,roughness:.42,metalness:.25,clearcoat:1,clearcoatRoughness:.04,side:T.DoubleSide}),
      black:S(0x0b0b0c,{roughness:.72,side:T.DoubleSide}),inner:S(0x050506,{roughness:.95,side:T.DoubleSide}),gloss:P(0x070708,{roughness:.12,clearcoat:1}),
      chrome:S(0xe4e6e8,{metalness:1,roughness:.09,side:T.DoubleSide}),chromeD:S(0xaeb2b6,{metalness:1,roughness:.2,side:T.DoubleSide}),wchr:S(0xaeb2b6,{metalness:1,roughness:.2,side:T.DoubleSide}),wire:S(0x3a3c40,{metalness:.9,roughness:.25}),
      ws:P(0x0a0d0c,{roughness:.02,transparent:true,opacity:.34,side:T.DoubleSide,envMapIntensity:1.1}),sg:P(0x0a0d0c,{roughness:.02,transparent:true,opacity:.45,side:T.DoubleSide}),
      fogs:P(0x8f9aa4,{roughness:.08,metalness:.55,clearcoat:1,clearcoatRoughness:.02}),fogr:S(0x17181a,{roughness:.5,side:T.DoubleSide}),clear:P(0xffffff,{side:T.DoubleSide,roughness:.03,transparent:true,opacity:.16,depthWrite:false}),
      hex:S(0x101012,{alphaMap:hx.a,alphaTest:.5,bumpMap:hx.b,bumpScale:3,roughness:.4,metalness:.4,side:T.DoubleSide}),
      fog:P(0xc4c4c0,{roughness:.16,clearcoat:1,clearcoatRoughness:.03}),marker:P(0xffffff,{roughness:.16,clearcoat:1}),tail:P(0xffffff,{roughness:.14,clearcoat:1,clearcoatRoughness:.02,emissive:0xffffff,emissiveIntensity:0}),
      refl:P(0x7a0b0d,{roughness:.25,clearcoat:1}),drl:S(0xdfe6ea,{roughness:.3,emissive:0xdcebff,emissiveIntensity:0}),
      seat:S(0x3c3e40,{roughness:.95}),dash:S(0x0b0c0d,{roughness:.8}),tire:S(0x0a0a0b,{roughness:.9,bumpScale:-4}),rotor:S(0x8d9094,{side:T.DoubleSide,metalness:.95,roughness:.34}),caliper:P(0x55585c,{roughness:.4,metalness:.3,clearcoat:.6}),
      rim:P(0x0b0b0c,{roughness:.55,metalness:.4,side:T.DoubleSide}),lip:P(0x0b0b0c,{roughness:.5,metalness:.4,side:T.DoubleSide}),smoke:P(0x050505,{transparent:true,opacity:.62,roughness:.05,side:T.DoubleSide}),
      tip:S(0xd8dadd,{metalness:1,roughness:.16,side:T.DoubleSide}),reflector:S(0xd9dcdf,{metalness:1,roughness:.18,side:T.DoubleSide,flatShading:false}),reflF:S(0xd9dcdf,{metalness:1,roughness:.14,side:T.DoubleSide,flatShading:true}),halo:S(0xffffff,{emissive:0xf3f7ff,emissiveIntensity:.0,roughness:.4}),bulb:S(0xffffff,{emissive:0xfff0d0,emissiveIntensity:0}),
      steel:S(0x9a9da1,{metalness:1,roughness:.35})};
    {const pt=()=>P(0x1a2230,{metalness:.7,roughness:.36,clearcoat:1,clearcoatRoughness:.035,side:T.DoubleSide}),bk=()=>S(0x0b0b0c,{roughness:.72,side:T.DoubleSide}),q={pp:pt(),ppx:pt(),ppb:bk(),ppbx:bk()};for(const k in q)occ(q[k],k==='pp',false,k.endsWith('x'),false,false,true);
    for(const[k,m]of Object.entries(this.m))occ(m,/^(paint|hood|trunk)$/.test(k),/^(seat|dash)$/.test(k),/^(tire|rim|lip|rotor|caliper|steel|wchr)$/.test(k),k==='ws',/^(tail|marker|fog|fogs)$/.test(k));Object.assign(this.m,q)}
    this.m.tire.bumpMap=X.tread();this.m.tire.bumpMap.repeat.set(26,1);
    this.fogT={stock:uvm(X.fog(0),.395,1.005,.288,.390),yellow:uvm(X.fog(1),.395,1.005,.288,.390)};this.m.fog.map=this.fogT.stock;this.m.marker.map=uvm(X.marker(),.70,.95,.578,.716);
    this.tailT={};for(const k of['stock','smoke','crystal'])this.tailT[k]=[uvm(X.tail(k,0),.35,1.12,.655,.88),uvm(X.tail(k,1),.35,1.12,.655,.88)];
  }
  slot(n,objs,parent=this.body){const o=this.slots[n];if(o){o.parent.remove(o);o.traverse(e=>{if(e.geometry&&!e.geometry.userData.shared)e.geometry.dispose();if(e.isInstancedMesh)e.dispose()})}const g=new T.Group();g.name=n;for(const x of objs)if(x)g.add(x);this.slots[n]=g;parent.add(g)}
  async base(){const m=this.m,b=this.body;
    const L=await Promise.all([part('paint',m.paint),part('trunk',m.trunk),part('hood0',m.hood),part('cowl',m.black),part('ws',m.ws,{cast:false}),part('rw',m.ws,{cast:false}),part('chrome_dlo',m.chrome),part('sg',m.sg,{cast:false}),part('bpil',m.black),part('marker',m.marker,{uv:'front'}),part('tail',m.tail,{uv:'rear'}),part('hrec',m.black),part('tube1',m.paint),part('tube2',m.paint),
      part('mirror',m.paint),part('mirror_glass',m.chrome),part('handle',m.chrome),part('fuel',m.inner,{mirror:'R',cast:false}),part('under',m.inner),part('interior',m.seat,{mirror:false}),part('dashb',m.dash,{mirror:false}),part('steering',m.dash,{mirror:false})]);
    b.add(...L);const pl=new T.Mesh(new T.BoxGeometry(.004,.33,.165),[0,0,0,0,0,0].map(()=>m.black));this.plateMat=occ(S(0xffffff,{map:X.plate(),roughness:.4}));
    const mk=(x,z,ry)=>{const g=new T.Group(),q=new T.Mesh(new T.PlaneGeometry(.29,.17),this.plateMat),f=new T.Mesh(new T.BoxGeometry(.305,.185,.008),m.black);f.position.z=-.006;g.add(f,q);const h=new T.Group();h.add(g);g.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(new T.Vector3(0,1,0),new T.Vector3(0,0,1),new T.Vector3(1,0,0)));h.rotation.z=ry;h.position.set(x,0,z);return h};
    this.pf=mk(2.302,.318,0);this.pr=mk(-2.500,.788,Math.PI);b.add(this.pf,this.pr);
    const bd=(t,it,y,z,w)=>{const q=new T.Mesh(new T.PlaneGeometry(w,w/4),occ(S(0xffffff,{map:X.badge(t,it),transparent:true,metalness:.5,roughness:.25,polygonOffset:true,polygonOffsetFactor:-2})));q.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(new T.Vector3(0,-1,0),new T.Vector3(0,0,1),new T.Vector3(-1,0,0)));const h=new T.Group();h.add(q);h.position.set(-2.5165+.085*(Math.abs(y)/.8)**2.6-.002,y,z);h.rotation.z=y>0?-.055:.055;b.add(h)};
    bd('Gloria',1,.415,.850,.15);bd('GRAN TURISMO',0,-.415,.850,.17);
    const em=new T.Mesh(new T.CylinderGeometry(.021,.015,.006,5),m.chrome);em.rotation.z=Math.PI/2;em.position.set(-2.506,0,.918);b.add(em);
    const wp=new T.Group();for(const[y0,y1]of[[-.52,.02],[.03,.56]]){const a=new T.Vector3(1.014-.155*(Math.abs(y0)/.7)**2.1,y0,.962),c=new T.Vector3(.990-.155*(Math.abs(y1)/.7)**2.1,y1,.973),h=new T.Mesh(new T.CylinderGeometry(.006,.006,a.distanceTo(c),6),m.black);h.position.lerpVectors(a,c,.5);h.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),c.clone().sub(a).normalize());wp.add(h)}b.add(wp);
    this.glows=[];const sp=(x,y,z,c,s,k)=>{const q=new T.Sprite(new T.SpriteMaterial({map:c,blending:T.AdditiveBlending,depthWrite:false,transparent:true}));q.position.set(x,y,z);q.scale.setScalar(s);q.userData.k=k;q.visible=false;b.add(q);this.glows.push(q)};
    const w=X.glow('rgba(255,236,200,A)'),r=X.glow('rgba(255,40,24,A)');for(const s of[1,-1]){sp(2.17,.443*s,.645,w,.40,'h');sp(2.13,.611*s,.652,w,.62,'h');sp(-2.52,.66*s,.735,r,.5,'t')}
    this.spots=[1,-1].map(s=>{const l=new T.SpotLight(0xffeccb,0,16,.42,.7,1.4);l.position.set(2.2,.55*s,.65);l.target.position.set(8,.75*s,-.35);b.add(l,l.target);return l});
  }
  lamps(kind){const m=this.m,o=[];for(const s of[1,-1])for(const[y,z,low,k]of[[.443,.645,0,.905],[.611,.652,1,1.054]]){const g=new T.Group();g.position.set(Xf(y+.045,z)-.012,y*s,z);g.scale.set(k,1,k);g.rotation.z=-Math.PI/2; // lathe y -> +x
      const add=(geo,mat)=>{const q=new T.Mesh(geo,mat);g.add(q);return q};
      if(kind==='lens'){add(lathe([[.0,-.05],[.071,-.05],[.0725,.0]]),m.gloss);add(lathe([[.034,-.03],[.036,-.012],[.0395,-.010],[.041,-.03]]),m.chromeD);const e=add(new T.SphereGeometry(.0345,32,16,0,7,0,1.5),this.lensMat??=occ(P(0xdfeaf4,{roughness:.0,metalness:.2,clearcoat:1,emissive:0xfff3dc,emissiveIntensity:0})));e.position.y=-.026;e.scale.y=.75;
        const t=add(new T.TorusGeometry(.0585,.0042,10,64),m.halo);t.rotation.x=Math.PI/2;t.position.y=-.016}
      else{const pts=[];for(let i=0;i<=16;i++){const r=.004+.0665*i/16;pts.push([r,-.062+.050*(r/.07)**2+(low?0:.0016*Math.sin(i*2.4))])}const gm=lathe(pts,low?48:26);add(gm,low?m.reflector:m.reflF);if(low){add(lathe([[0,-.012],[.013,-.014],[.016,-.034]],24),m.chromeD)}else add(new T.CylinderGeometry(.006,.006,.03,12),m.bulb).position.y=-.042;add(new T.CylinderGeometry(.007,.007,.026,12),m.bulb).position.y=-.040;
        add(lathe([[.0685,-.012],[.0725,-.010],[.0725,.002],[.069,.003]]),m.chromeD)}
      const dome=[];for(let i=0;i<=12;i++){const a=i/12;dome.push([.0705*a+1e-4,.012*(1-a*a)])}const gl=add(lathe(dome,48),kind==='smoke'?(this.smk??=occ(P(0x08090a,{transparent:true,opacity:.62,roughness:.05,clearcoat:1,side:T.DoubleSide}))):kind==='yellow'?(this.yel??=occ(P(0xf0c020,{transparent:true,opacity:.62,roughness:.05,clearcoat:1}))):kind==='stock'&&low?(this.flut??=(()=>{const t=X.ribs();t.repeat.set(16,1);return occ(P(0xe8ece8,{transparent:true,opacity:.42,roughness:.12,clearcoat:1,bumpMap:t,bumpScale:3}))})()):m.clear);
      if(gl.material===this.flut){const p=gl.geometry.attributes.position,u=gl.geometry.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getZ(i)*6+.5,0)}
      o.push(g)}this.slot('lamps',o)}
  fogs(kind){const m=this.m,o=[];if(kind==='kb')for(const s of[1,-1]){const kb=kind==='kb',y=.660,z=kb?.311:.345,g=new T.Group(),x=2.268-.15*(y/.8)**2.5+(kb?.004:.010);g.position.set(x-.005,y*s,z);g.rotation.z=-Math.PI/2;const w=new T.Group();w.add(g);const add=(ge,ma)=>{const q=new T.Mesh(ge,ma);g.add(q);return q};
      const pts=[];for(let i=0;i<=14;i++)pts.push([.002+.036*i/14,-.022+.022*(i/14)**2+.0007*Math.sin(i*2.6)]);add(lathe(pts,20),m.reflector);add(new T.CylinderGeometry(.006,.006,.022,12),m.bulb).position.y=-.012;add(lathe([[.0375,0],[.0415,.002],[.0415,-.012]],40),kb?m.chromeD:m.black);
      const d=[];for(let i=0;i<=10;i++)d.push([.038*i/10+1e-4,.007*(1-(i/10)**2)]);add(lathe(d,40),m.clear);if(!kb){g.scale.set(1.0,1,1.75);g.rotation.set(Math.PI/2,0,-Math.PI/2);w.position.copy(g.position);w.position.x-=.010;g.position.set(0,0,0);w.rotation.z=s*.35}o.push(w)}
    this.slot('fogs',o)}
  async grille(kind){const m=this.m,o=[],z0=.581,z1=.716,hw=z=>.325-.008*(z-.576)/.138,Xg=(y,z)=>Xf(y,z)+.058*Math.min(1,Math.max(0,(.402-Math.abs(y))/.064)),top=y=>.724-.010*(Math.abs(y)/.32)**2;
    const zone=await part('grille_zone',m.inner,{cast:false});zone.position.x=-.045;o.push(zone);
    const bar=(a,b,t,d,mat,n=6)=>{ // ribbon box following the bow
      const pos=[],idx=[],dir=new T.Vector2(b[0]-a[0],b[1]-a[1]).normalize(),nx=-dir.y*t/2,nz=dir.x*t/2;for(let i=0;i<=n;i++){const y=a[0]+(b[0]-a[0])*i/n,z=a[1]+(b[1]-a[1])*i/n,x=Xg(y,z)+.008;pos.push(x,y+nx,z+nz,x,y-nx,z-nz,x-d,y+nx,z+nz,x-d,y-nx,z-nz);if(i<n){const k=i*4;for(const[p,q]of[[0,1],[1,3],[3,2],[2,0]])idx.push(k+p,k+q,k+4+p,k+q,k+4+q,k+4+p)}}
      idx.push(0,2,1,1,2,3);const k=n*4;idx.push(k,k+1,k+2,k+1,k+3,k+2);const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);const h=g.toNonIndexed();h.computeVertexNormals();const q=new T.Mesh(h,mat);q.castShadow=false;o.push(q)};
    const fr=kind==='oem'||kind==='vert'||kind==='bill'?m.chrome:m.gloss,ft=kind==='mesh'||kind==='oem'?.012:.016;
    bar([-hw(z0),z0],[hw(z0),z0],ft,.03,fr,16);for(let i=0;i<16;i++){const y0=-.315+.63*i/16,y1=y0+.63/16;bar([y0,top(y0)-.006],[y1,top(y1)-.006],ft,.03,fr,1)}for(const s of[1,-1])bar([s*hw(z0),z0],[s*hw(z1),z1+.001],ft,.03,fr,4);
    if(kind==='oem'){const e=new T.Mesh(new T.CylinderGeometry(.03,.03,.008,6),m.chrome);e.rotation.z=Math.PI/2;e.position.set(2.247,0,.652);o.push(e);const e2=new T.Mesh(new T.BoxGeometry(.006,.13,.007),m.chrome);e2.position.set(2.249,0,.652);o.push(e2)}
    if(kind==='mesh'||kind==='oem'){const st=.034,sl=.62;for(const s of[1,-1])for(let c=-.62;c<.62;c+=st){ // diagonal wires clipped to the opening
        let a=null,b=null;for(let i=0;i<=40;i++){const z=z0+(z1-z0)*i/40,y=c+s*(z-z0)/sl*1.0;if(Math.abs(y)<hw(z)-.002&&z<top(y)-.008){a??=[y,z];b=[y,z]}}if(a&&b&&b[1]-a[1]>.004)bar(a,b,.0062,s>0?.012:.017,m.wire,4)}}
    if(kind==='vert')for(let y=-.285;y<=.286;y+=.0238)bar([y,z0+.006],[y*1.04,Math.min(z1,top(y)-.012)],.0085,.022,m.chrome,2);
    if(kind==='bill')for(let z=.612;z<.722;z+=.0215)bar([-hw(z)+.004,z],[hw(z)-.004,z],.0085,.022,m.chrome,16);
    if(kind==='slat')for(let z=.618;z<.716;z+=.032)bar([-hw(z)+.004,z],[hw(z)-.004,z],.013,.026,m.gloss,16);
    this.slot('grille',o)}
  async wheel(c){const m=this.m,k=c.dia/18,Rl=c.dia*.0127+.0125,D={five:[5,.070],mesh:[15,.050],six:[6,.018],fin:[15,.034]}[c.wheel],w=c.width*.0254,tw=w+.012,RT=Math.max(.320,Rl+.066);
    const g=new T.Group(),q=new T.Group();g.add(q);const face=D[1]*(c.width/9),add=(ge,ma)=>{const e=new T.Mesh(ge,ma);e.castShadow=e.receiveShadow=true;q.add(e);return e};
    const gs=await geo('w_'+c.wheel),d=M['w_'+c.wheel];const im=new T.InstancedMesh(gs,m.rim,D[0]),bs=new T.Matrix4().compose(new T.Vector3(...d.lo),new T.Quaternion(),new T.Vector3(d.s,d.s,d.s)),sc=new T.Matrix4().makeScale(k,1,k).setPosition(0,-face,0);
    for(let i=0;i<D[0];i++)im.setMatrixAt(i,new T.Matrix4().makeRotationY(i*2*Math.PI/D[0]).premultiply(sc).multiply(bs));im.castShadow=true;im.frustumCulled=false;q.add(im);
    if(c.wheel!=='five'){const h=await geo('w_hub'),e=M.w_hub,im2=new T.InstancedMesh(h,m.rim,5),b2=new T.Matrix4().compose(new T.Vector3(...e.lo),new T.Quaternion(),new T.Vector3(e.s,e.s,e.s)),o2=new T.Matrix4().setPosition(0,-face-({mesh:.022,six:.026,fin:.034}[c.wheel]||0),0);for(let i=0;i<5;i++)im2.setMatrixAt(i,new T.Matrix4().makeRotationY(i*2*Math.PI/5).premultiply(o2).multiply(b2));im2.frustumCulled=false;q.add(im2)}
    const hb=-face-({five:.040,mesh:.034,six:.040,fin:.046}[c.wheel]);for(let i=0;i<5;i++){const a=(i+.5)*2*Math.PI/5,n=add(new T.CylinderGeometry(.0085,.0095,.026,6),m.steel);n.position.set(.0572*Math.sin(a),hb-.004,.0572*Math.cos(a))}
    add(lathe([[0,hb+.016],[.018,hb+.0155],[.029,hb+.012],[.0315,hb+.004],[.0315,hb-.03]],32),c.wheel==='five'?m.rim:m.wchr);
    const Rb=.2135*k; add(lathe([[Rl-.004,-.006],[Rl,-.001],[Rl-.001,.0025],[Rl-.006,.003],[Rl-.012,0],[Rl-.0145,-.008],[Rl-.017,-.020],[Rb+.004,-.026],[Rb,-.034],[Rb-.001,-face-.030],[Rb-.010,-face-.06],[Rb-.012,-w+.03],[Rl-.006,-w+.004],[Rl,-w]],96),m.lip);
    const sh=RT-Rl,y0=-.004,y1=-w+.004,mid=-w/2,h=tw/2,pr=[[Rl-.010,y0-.006],[Rl+.002,y0+.004],[Rl+sh*.25,mid+h+.004],[Rl+sh*.55,mid+h+.005],[RT-.016,mid+h-.003],[RT-.006,mid+h-.012],[RT-.0015,mid+h-.024],[RT,mid+h*.55],[RT+.0005,mid]];
    const full=[...pr,...pr.slice(0,-1).reverse().map(([r,y])=>[r,2*mid-y])],tg=lathe(full.reverse(),96),uv=tg.attributes.uv,po=tg.attributes.position;for(let i=0;i<uv.count;i++){const r=Math.hypot(po.getX(i),po.getZ(i));uv.setY(i,r>RT-.012?(po.getY(i)-mid)/(tw)+.5:.5)}add(tg,m.tire);
    for(const r of[Rl+sh*.40,Rl+sh*.62]){const t=add(new T.TorusGeometry(r,.0012,5,96),m.tire);t.rotation.x=Math.PI/2;t.position.y=mid+h+.0045}
    g.userData={RT,w,face};return g}
  async setWheels(c){const cal=await geo('caliper'),cd=M.caliper;const o=[];
    for(const f of[1,-1]){const wc={...c,width:c.width+(f<0&&c.width>=8.5?.5:0)},proto=await this.wheel(wc);for(const s of[1,-1]){const h=new T.Group(),st=new T.Group();h.add(st);const w=proto.clone();w.rotation.y=(f+1)*.31;st.add(w);if(s<0)w.traverse(e=>{});
        const br=new T.Group();br.position.y=-Math.max(.105,wc.width*.0127+.02,proto.userData.face+.107);const big=c.brake!=='stock',rr=(big?.172:.146);const rot=new T.Mesh(lathe([[.075,-.013],[rr,-.013],[rr+.002,-.011],[rr+.002,.011],[rr,.013],[.075,.013],[.074,.034],[0,.035]],64),this.m.rotor);br.add(rot);
        const ca=new T.Mesh(cal,this.m.caliper);ca.scale.setScalar(cd.s);ca.position.set(...cd.lo);const cg=new T.Group();cg.add(ca);cg.scale.setScalar(big?1.10:.90);cg.rotation.y=f>0?Math.PI-.15:.15;br.add(cg);st.add(br);
        // axis: local +y -> outward
        st.rotation.x=0;h.position.set(AX*f,s*c.track,proto.userData.RT);h.userData={f,s};if(s<0)st.rotation.z=Math.PI;const piv=new T.Group();piv.add(h);o.push(piv)}}
    this.slot('wheels',o,this.wheels);this.stance(c)}
  stance(c){const sl=this.slots.wheels;if(!sl)return;for(const p of sl.children){const h=p.children[0],{f,s}=h.userData;h.rotation.x=-s*(f>0?c.camF:c.camR)*Math.PI/180;h.position.y=s*(c.track+(f<0?.004:0))+0;h.rotation.z=f>0?(c.steer||0):0}
    const zf=c.rideF,zr=c.rideR;this.body.position.z=(zf+zr)/2;this.body.rotation.y=-Math.atan2(zf-zr,2*AX)}
  exhaust(k){const m=this.m,o=[];const tip=(y,z,r,L=.16,x=-2.60,ov=1,mat=m.tip)=>{const g=new T.Mesh(lathe([[r-.006,L],[r-.006,.004],[r-.003,0],[r,.003],[r,L]],40),mat);g.scale.z=1;g.rotation.z=-Math.PI/2;g.position.set(x,y,z);const w=new T.Group();w.add(g);g.scale.x=ov;const e=new T.Mesh(new T.CircleGeometry(r-.005,24),m.inner);e.rotation.y=-Math.PI/2;e.position.set(x+.09,y,z);w.add(e);g.castShadow=true;o.push(w)};
    if(k==='stock')for(const y of[.50,.57])tip(y,.236,.027,.16,-2.53);
    const oval=(y,z,r,ov,x)=>{const n=o.length;tip(y,z,r,.18,x);o[n].children[0].scale.set(ov,1,1);o[n].children[1].scale.set(1,ov,1)};
    if(k==='twin')for(const s of[1,-1])for(const d of[-.052,.052])tip(s*.53+d,.205,.044,.18,-2.605);
    if(k==='oval')for(const s of[1,-1])oval(s*.515,.212,.043,1.35,-2.600);
    if(k==='kbw')for(const d of[-.058,.058])oval(.468+d,.236,.040,1.28,-2.600);
    if(k==='ti')tip(.480,.215,.0575,.22,-2.62,1,this.ti??=occ(S(0x8d84b8,{metalness:1,roughness:.22,side:T.DoubleSide})));
    this.slot('exhaust',o)}
  color(c){const F={gloss:[.12,.30,1],metal:[.72,.34,1],pearl:[.35,.30,1],matte:[.35,.62,0],satin:[.55,.45,.25]}[c.finish],set=(m,car)=>{if(car){m.map=this.m.carbon.map;m.color.set(0xffffff);m.metalness=.25;m.roughness=.42;m.clearcoat=1;m.clearcoatRoughness=.04}else{m.map=null;m.color.set(c.color);m.metalness=F[0];m.roughness=F[1];m.clearcoat=F[2];m.clearcoatRoughness=.035}m.needsUpdate=true};
    for(const k of['paint','hood','trunk','pp','ppx'])set(this.m[k],0)}
  rimFinish(k){const F={black:[0x0c0c0d,.5,.5,.0],gloss:[0x08080a,.4,.18,1],silver:[0xb9bdc2,.9,.3,.6],polish:[0xe2e5e8,1,.10,0],gold:[0xb58a3a,.85,.28,.7],bronze:[0x6b4a2c,.8,.38,.3],white:[0xe9e9e6,.05,.35,1],gun:[0x3b3e43,.85,.3,.6]},two={goldlip:['gold','polish'],blacklip:['gloss','polish'],silverlip:['silver','polish']}[k]||[k,k];
    ['rim','lip'].forEach((n,i)=>{const f=F[two[i]],m=this.m[n];m.color.set(f[0]);m.metalness=f[1];m.roughness=f[2];m.clearcoat=f[3];m.needsUpdate=true})}
  light(on,kind){const m=this.m;for(const s of this.glows){s.visible=on;s.material.opacity=this.glow??1};m.bulb.emissiveIntensity=on?9:0;m.halo.emissiveIntensity=on?2.6:.0;if(this.lensMat)this.lensMat.emissiveIntensity=on?5:0;m.reflector.emissive.set(0xffe6b8);m.reflector.emissiveIntensity=on?.30:0;m.reflF.emissive.set(0xffe6b8);m.reflF.emissiveIntensity=on?.34:0;m.tail.emissiveIntensity=on?1.5:0;m.drl.emissiveIntensity=on?3:.05;for(const l of this.spots)l.intensity=on?38:0;this.on=on}
  async apply(c,p={}){const m=this.m,ch=k=>k.some(x=>p[x]!==c[x]),J=[];
    const bump=async(slot,n,list,mirror=true)=>{const o=[part(n,m.pp,{mirror})];for(const[l,ma,uv]of list)if(M[`${n}_${l}`])o.push(part(`${n}_${l}`,ma,{uv,cast:false,mirror}));const r=await Promise.all(o);this.slot(slot,r)};
    const one=async(slot,n,mat,o)=>this.slot(slot,n?await Promise.all([].concat(n).map(x=>part(x,mat,o))):[]);
    const cb=m.carbon;
    if(ch(['front']))J.push(bump('front','f_'+c.front,[['in',m.ppb],['mesh',m.hex,'front'],['fog',m.fog,'front'],['fogs',m.fogs]]).then(()=>{this.pf.position.set(...{gt:[2.302,0,.318],kb:[2.302,0,.335],eu:[2.302,0,.372],jp:[2.302,0,.345]}[c.front]);this.fogs(c.front)}));
    if(ch(['rear']))J.push(bump('rear','r_'+c.rear,[['in',m.ppb]],c.rear!=='jp'&&c.rear!=='kb').then(()=>{if(c.rear==='jp'){const q=new T.Mesh(new T.CircleGeometry(.10,24),m.inner);q.rotation.y=-Math.PI/2;q.position.set(-2.44,.335,.205);q.scale.y=.55;this.slots.rear.add(q)}}));
    if(ch(['side']))J.push(one('side','s_'+c.side,m.pp));
    if(ch(['blade']))J.push(one('blade',c.blade&&'blade',m.black));
    if(ch(['lip']))J.push(one('lip',c.lip!=='none'&&'flip',m.pp));
    if(ch(['rlip']))J.push(one('rlip',c.rlip&&'rlip',m.pp));if(ch(['wide']))J.push(one('wide',c.wide!=='none'&&'flare',c.wide==='paint'?m.pp:m.ppb));
    if(ch(['spoiler']))J.push((async()=>{const s=c.spoiler,o=s==='kb'?[await part('duck',m.pp)]:s==='jp'?[await part('wing_jp',m.pp)]:s==='gt'?[await part('wing_gt',cb,{uv:'top'}),await part('wing_gt_legs',m.gloss)]:[];this.slot('spoiler',o)})());
    if(ch(['roof']))J.push(one('roof',c.roof!=='none'&&'roofvisor',c.roof==='carbon'?cb:m.paint,{uv:'top'}));
    if(ch(['hoodsp']))J.push(one('hoodsp',c.hoodsp!=='none'&&'hoodsp',c.hoodsp==='carbon'?cb:m.paint,{uv:'top'}));
    if(ch(['color','finish']))this.color(c);if(ch(['rim']))this.rimFinish(c.rim);
    if(ch(['grille']))J.push(this.grille(c.grille));if(ch(['optic'])){this.lamps(c.optic);m.fog.map=this.fogT[c.optic==='yellow'?'yellow':'stock'];m.marker.color.set(c.optic==='smoke'?0x3a3b3c:0xc9c9c6)}
    if(ch(['tail'])){m.tail.map=this.tailT[c.tail][0];m.tail.emissiveMap=this.tailT[c.tail][1];m.tail.needsUpdate=true}
    if(ch(['tint'])){const t={none:[.22,.26],light:[.34,.45],mid:[.42,.78],dark:[.62,.94]}[c.tint];m.ws.opacity=t[0];m.sg.opacity=t[1]}
    if(ch(['exhaust']))this.exhaust(c.exhaust);if(ch(['brake','brakeColor']))m.caliper.color.set(c.brake==='stock'?0x55585c:c.brakeColor);
    if(ch(['wheel','dia','width','brake','track']))J.push(this.setWheels(c));
    await Promise.all(J);this.stance(c);this.light(c.lights,c.optic)}
}
