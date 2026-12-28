// What makes a plain drive worth another one: points for close passes and slides, stopwatch runs, a film camera, the key in the ignition, hazard lights
import * as T from 'three';
import * as X from './tex.js';
const cl=(v,a,b)=>v<a?a:v>b?b:v,hy=Math.hypot,rd=(a,b)=>a+Math.random()*(b-a);
const mem=(k,v)=>{try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');localStorage.setItem(k,JSON.stringify(v))}catch{}return null};
export function makeExtra(D,{on,say}){
  const p=D.p,A={bank:0,run:0,mult:1,n:0,left:0,text:'',best:mem('gloria-run')||0,rec:mem('gloria-times')||{},hz:false,off:false,last:null},HOLD=5;
  // ---- points. A run grows with every close pass and every metre sideways; it is kept if nothing happens for five seconds and lost in a crash
  const add=(pts,text)=>{A.run+=pts*A.mult;A.left=HOLD;A.text=text;A.tt=D.time};
  const keep=()=>{if(A.run<1){A.run=0;return}const r=Math.round(A.run/10)*10;A.bank+=r;const rec=r>A.best;if(rec){A.best=r;mem('gloria-run',r)}A.last={r,rec,t:D.time};A.run=0;A.mult=1;A.n=0};
  const lose=()=>{if(A.run>=50)A.last={r:0,lost:1,t:D.time};A.run=0;A.mult=1;A.n=0;A.left=0;A.dr=0};
  const passes=()=>{const L=D.city?.traffic?.cars;if(!L||D.place!=='city')return;const cy=Math.cos(p.yaw),sy=Math.sin(p.yaw),wx=p.vx*cy-p.vy*sy,wz=p.vx*sy+p.vy*cy,v=hy(p.vx,p.vy);for(const c of L){const dx=c.x-p.x,dz=c.z-p.z;if(Math.abs(dx)>16||Math.abs(dz)>16){c.eu=undefined;continue}const u=dx*cy+dz*sy,w=-dx*sy+dz*cy,co=Math.cos(c.a-p.yaw),o=c.eu;c.eu=u;if(o===undefined||o<=0||u>0||c.st||v<11||c.pd&&D.time-c.pd<4)continue;
      const side=Math.abs(w)-(p.hw||.9)-(Math.abs(co)*c.W+Math.abs(Math.sin(c.a-p.yaw))*c.half),rel=(wx-c.vx)*cy+(wz-c.vz)*sy;if(side<-.1||side>1.7||rel<3.5||Math.abs(co)<.5)continue;c.pd=D.time;A.n++;A.mult=Math.min(8,1+(A.n>>1));const s=Math.max(.05,side),on_=co<0;add((40+130*(1.7-s)/1.7)*(1+(v-11)/22)*(on_?1.7:1),(s<.4?'На волоске':s<.9?'Впритирку':'Рядом')+(on_?', встречная':'')+` ${s.toFixed(1).replace('.',',')} м`)}};
  const slides=dt=>{const v=hy(p.vx,p.vy),a=Math.abs(p.drift||0),ok=p.vx>5.5&&v>6.5&&a>12&&a<100&&!p.rough;if(ok){A.dr=(A.dr||0)+dt;if(A.dr>.35){const g=a*v*.16*dt;A.run+=g*A.mult;A.dp=(A.dp||0)+g;A.left=Math.max(A.left,2.2);A.text=`Занос ${a.toFixed(0)}°`;A.tt=D.time;if(A.dp>420){A.dp=0;A.n+=1;A.mult=Math.min(8,1+(A.n>>1))}}}else A.dr=0};
  // ---- stopwatch: from a standstill to 100 and 200, from 100 to a stop. Snow has a list of its own
  const W={arm:0,t0:0,k:0,pv:0,b:null,show:[],at:-99},key=()=>D.carX.kind+(p.mu<1?'_s':''),note=(n,val,txt)=>{const r=A.rec[key()]??={},was=r[n],rec=was===undefined||val<was;if(rec){r[n]=+val.toFixed(2);mem('gloria-times',A.rec)}if(D.time-W.at>9)W.show=[];W.show=W.show.filter(q=>q.n!==n);W.show.push({n,txt,rec:rec&&was!==undefined});W.at=D.time};
  const watch=dt=>{const v=p.kmh*(p.vx<0?-1:1),t=D.time,q=W.pv,cross=k=>t-dt*(v-k)/Math.max(1e-3,v-q),bad=p.hit>1.5||p.hits.length;if(Math.abs(v)<.6)W.arm+=dt;else if(W.arm>.25&&q<=.6&&v>0&&p.gas>.02){W.t0=t-dt;W.k=1}if(Math.abs(v)>=.6)W.arm=0;if(bad||v<-.5||W.k&&v<q-9*dt*3.6)W.k=0;
    if(W.k===1&&v>=100){const s=cross(100)-W.t0;note('a',s,s);W.k=2}if(W.k===2&&v>=200){const s=cross(200)-W.t0;note('b',s,s);W.k=0}
    const B=W.b;if(!B&&q>=100&&v<100&&p.brk>.35&&!bad)W.b={t:t,x:0,r:0};else if(B){B.x+=Math.abs(p.vx)*dt;B.r=p.brk<.2?B.r+dt:0;if(bad||B.r>.25||v>101)W.b=null;else if(v<.8){note('c',B.x,B.x);W.b=null}}W.pv=v};
  A.times=()=>D.time-W.at<8?W.show:[];A.clock=()=>W.k&&p.kmh>12&&p.gas>.6?{k:W.k,t:D.time-W.t0}:null;
  // ---- hazard lights: four amber lamps at the corners, in step
  const glow=X.glow('rgba(255,150,28,A)'),L=[];const lamps=()=>{const S=D.dmg.spot(),b=D.carX.body;if(L.k===D.carX.kind)return;for(const e of L)e.removeFromParent();L.length=0;L.k=D.carX.kind;for(const[k,q]of[[1,S.lamp],[-1,S.tail]])for(const s of[1,-1]){const e=new T.Sprite(new T.SpriteMaterial({map:glow,blending:T.AdditiveBlending,depthWrite:false,transparent:true}));e.position.set(q[0]+k*.07,s*(q[1]+.09),q[2]);e.userData.n=new T.Vector3(k,s*.55,0).normalize();e.visible=false;e.name='hz';b.add(e);L.push(e)}};
  const q0=new T.Vector3(),q1=new T.Vector3();const blink=()=>{const lit=A.hz&&Math.sin(D.time*9.4)>-.1;if(lit!==A.lit){A.lit=lit;if(A.hz)D.snd?.shot('gear',D.inCab?.085:.02,lit?3.1:2.6)}if(!lit){for(const e of L)e.visible=false;return}lamps();const nt=D.mood==='day'?.55:1;for(const e of L){e.getWorldPosition(q0);q1.copy(e.userData.n).transformDirection(D.carX.body.matrixWorld);const d=q0.sub(D.cam.position),l=d.length(),f=-d.dot(q1)/l,on=f>.02&&!D.inCab;e.visible=on;if(on){e.scale.setScalar((.34+.030*l)*nt*Math.min(1,.4+f));e.material.opacity=Math.min(1,.35+f)}}};
  // ---- the key: a silent engine does not pull, the car can still roll
  A.key=v=>{v??=A.off;if(v===!A.off)return;A.off=!v;p.off=A.off;if(v&&D.snd){D.snd.igd=false;D.snd.ign()}say(v?'Мотор заведён':'Мотор заглушен',1400)};
  // ---- film: short shots cut one after another. Every shot is a place that moves with the car, or a place at the roadside
  const F=new T.Vector3(),R=new T.Vector3(),U=new T.Vector3(0,1,0),P0=new T.Vector3();let sh=null,li=-1;
  const S=[
    {t:6.5,go(){const v=Math.max(18,p.vx*1.25+13),s=Math.random()<.5?-1:1;const o={s,e:rd(.7,1.5)};let x=P0.x+F.x*v+R.x*6.4*s,z=P0.z+F.z*v+R.z*6.4*s;if(D.tr.free){const k=D.city.ray(P0.x,P0.z,x,z);if(k<.75)return null;x=P0.x+(x-P0.x)*k*.97;z=P0.z+(z-P0.z)*k*.97}else if(Math.abs(v)>60)return null;o.x=x;o.z=z;o.y=(D.tr.free?D.tr.Y(x,z):P0.y)+o.e;return o},at(o,k,c,l){c.set(o.x,o.y,o.z);l.copy(P0).addScaledVector(U,.62);const d=c.distanceTo(l);o.end=(c.x-P0.x)*F.x+(c.z-P0.z)*F.z<-26||d>90;return cl(2*Math.atan(3.0/d)*57.3,9,58)},v:5},
    {t:5,go:()=>({s:Math.random()<.5?-1:1}),at(o,k,c,l){rel(c,-1.0+k*.9,1.72*o.s,.40);rel(l,1.7,.98*o.s,.36);return 52},v:0,near:1},
    {t:7,go:()=>({a:rd(0,6.28),w:Math.random()<.5?-1:1,h:rd(.75,1.7)}),at(o,k,c,l){const a=o.a+o.w*k*1.25;rel(c,Math.cos(a)*6.3,Math.sin(a)*6.3,o.h);rel(l,.1,0,.62);return 38},v:0},
    {t:5.5,go:()=>({s:Math.random()<.5?-1:1}),at(o,k,c,l){rel(c,8.4-k*2.6,(1.9-k*1.1)*o.s,.62);rel(l,.8,0,.66);return 34},v:0},
    {t:6.5,go:()=>({s:Math.random()<.5?-1:1}),at(o,k,c,l){rel(c,-15+k*5,(5-k*4)*o.s,11.5-k*3.2);rel(l,3,0,.2);return 42},v:0},
    {t:5.5,go:()=>({s:Math.random()<.5?-1:1}),at(o,k,c,l){rel(c,-5.6+k*.8,2.2*o.s,.52);rel(l,2.4,.2*o.s,.72);return 44},v:0},
    {t:5,go:()=>({s:Math.random()<.5?-1:1}),at(o,k,c,l){rel(c,.6-k*1.0,5.6*o.s,.80);rel(l,.25-k*.2,0,.66);return 36},v:4}];
  const Fs=new T.Vector3(1,0,0),rel=(v,f,s,h)=>v.copy(P0).addScaledVector(Fs,f).addScaledVector(R,s).addScaledVector(U,h);
  A.film=(dt,P,fw,cp,ct,asp)=>{P0.copy(P);F.copy(fw).setY(0).normalize();const cut0=!sh;if(cut0||Fs.dot(F)<-.3)Fs.copy(F);Fs.lerp(F,1-Math.exp(-dt*3.2)).normalize();R.set(-Fs.z,0,Fs.x);let cut=cut0;for(let n=0;n<9;n++){if(sh&&sh.t<sh.S.t&&!sh.o.end)break;let i;do i=Math.random()*S.length|0;while(i===li);const s=S[i];if(p.kmh/3.6<s.v)continue;const o=s.go();if(!o)continue;li=i;sh={S:s,o,t:0};cut=true}
    if(!sh){sh={S:S[2],o:S[2].go(),t:0};li=2;cut=true}sh.t+=dt;const fov=sh.S.at(sh.o,cl(sh.t/sh.S.t,0,1),cp,ct);if(D.tr.free){if(sh.S!==S[0]){const k=D.city.ray(P.x,P.z,cp.x,cp.z);if(k<1){cp.x=P.x+(cp.x-P.x)*k*.95;cp.z=P.z+(cp.z-P.z)*k*.95}}cp.y=Math.max(cp.y,D.tr.Y(cp.x,cp.z)+.28)}else cp.y=Math.max(cp.y,D.tr.height(p.s+(cp.x-P.x)*D.tr.tx[p.hint]+(cp.z-P.z)*D.tr.tz[p.hint])+.34);return{fov:fov*(asp<1?1.35:1),cut}};
  A.filmEnd=()=>{sh=null};
  A.step=dt=>{if(dt<.002)return;if(!D.menu){if(on()){passes();slides(dt);if(p.hit>2.2)lose();else if(A.run>0&&(A.left-=dt)<=0)keep()}watch(dt)}blink();if(p.off!==A.off)p.off=A.off};
  A.reset=()=>{A.run=A.bank=0;A.mult=1;A.n=A.left=0;A.last=null;A.hz=false;W.k=0;W.b=null;W.arm=0;W.at=-99;if(A.off){A.off=false;p.off=false}};
  return A}
