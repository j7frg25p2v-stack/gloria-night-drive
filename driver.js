// The driver: body in the seat, sleeves that bend at the elbow, hands that hold the rim, let go and take it again.
// Body and hands: MakeHuman base mesh, CC0. Dressed, seated and closed round the wheel offline (model/build_driver.py).
import * as T from 'three';
import {occ} from './car.js';
const cl=(v,a,b)=>v<a?a:v>b?b:v,V3=(x,y,z)=>new T.Vector3(x,y,z),sm=t=>t*t*(3-2*t);
export async function makeDriver({mat,tex,CW,AX,RW=.1735}){
  const J=await(await fetch('parts/driver.json')).json(),B=Uint8Array.from(atob(J.b),c=>c.charCodeAt(0)).buffer,H=J.h,Q=J.meta,G=new T.Group();G.name='driver';J.b=null;
  const geo=n=>{const h=H[n],g=new T.BufferGeometry(),pos=o=>{const u=new Uint16Array(B,o,h.v*3),f=new Float32Array(h.v*3);for(let i=0;i<f.length;i++)f[i]=u[i]/65535*h.s+h.lo[i%3];return new T.BufferAttribute(f,3)},nor=o=>new T.BufferAttribute(Float32Array.from(new Int8Array(B,o,h.v*3),v=>v/127),3);g.setAttribute('position',pos(h.p));g.setAttribute('normal',nor(h.n));if(h.c!==undefined){const c=new Uint8Array(B,h.c,h.v*3),f=new Float32Array(h.v*3);for(let i=0;i<f.length;i++)f[i]=(c[i]/255)**2.2*(n==='hand'||n==='head'?[.60,.55,.53][i%3]:1);g.setAttribute('color',new T.BufferAttribute(f,3))}g.setIndex(new T.BufferAttribute(new Uint16Array(B,h.i,h.t*3),1));if(h.q!==undefined){g.morphAttributes.position=[pos(h.q)];g.morphAttributes.normal=[nor(h.m)]}return g};
  // every surface has two materials: one for the light inside the cabin, one for the look from the street
  const M={},two=(k,c,ro,o={},p={})=>{const e=occ(new T.MeshStandardMaterial({color:c,roughness:ro,side:T.DoubleSide,...o}),false,true);M[k]=[mat(c,ro,{o:{side:T.DoubleSide,...o},...p}),e]};
  const wv=tex.mesh.clone();wv.repeat.set(30,30);wv.needsUpdate=true;
  two('skin',0xffffff,.60,{vertexColors:true},{sheen:.12,spec:.55});two('jacket',0x23272f,.93,{},{sheen:.5});two('sleeve',0x23272f,.93,{normalMap:wv,normalScale:new T.Vector2(.26,.26)},{sheen:.5});two('jeans',0x1d2838,.95,{},{sheen:.35});two('shoes',0x111113,.6);two('hair',0x15100c,.82,{},{sheen:.4});two('eyes',0xffffff,.18,{vertexColors:true},{spec:1.4});two('watch',0x15161a,.30,{metalness:.6});two('dial',0xd9dee2,.35);
  const all=[],add=(g,k,par=G)=>{const m=new T.Mesh(g,M[k][1]);m.userData.k=k;m.castShadow=false;m.receiveShadow=true;par.add(m);all.push(m);return m};
  for(const n of['jacket','jeans','shoes'])add(geo(n),n);const head=new T.Group();G.add(head);add(geo('head'),'skin',head);for(const n of['hair','eyes'])add(geo(n),n,head);
  const hg=geo('hand'),YL=V3(0,1,0),UP=V3().crossVectors(AX,YL).normalize();if(UP.z<0)UP.negate();
  // ---- sleeves: a tube on a bent line, creased at the elbow and above the cuff
  const NR=46,NA=30,uvw=[];const sleeve=s=>{const g=new T.BufferGeometry(),n=NR*(NA+1),p=new Float32Array(n*3),q=new Float32Array(n*3),uv=new Float32Array(n*2),ix=[],h=new Float32Array(n);for(let i=0;i<NR;i++)for(let j=0;j<=NA;j++){const k=i*(NA+1)+j,u=i/(NR-1),a=j/NA*Math.PI*2;uv[k*2]=u*.62;uv[k*2+1]=j/NA*.32;
      const L=u*.62,e=Math.exp(-(((u-.50)/.13)**2)),c=Math.exp(-(((u-.90)/.085)**2)),t=Math.exp(-(((u-.12)/.12)**2)),r=(f,m,o)=>(1-Math.abs(Math.sin(L*f+m*Math.sin(a+o)+o*2.1)))**2;h[k]=.0030*r(17,1.3,.7+s)+e*(.0170*r(58,1.4,1.9)*(.50+.50*Math.cos(a))+.0065*r(36,2.3,.4))+c*.0110*r(92,.9,2.6+s)+t*.008*r(34,1.7,3.3)-.0030;if(i<NR-1&&j<NA)ix.push(k,k+1,k+NA+1,k+NA+1,k+1,k+NA+2)}
    g.setAttribute('position',new T.BufferAttribute(p,3).setUsage(T.DynamicDrawUsage));g.setAttribute('normal',new T.BufferAttribute(q,3).setUsage(T.DynamicDrawUsage));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(ix);const m=add(g,'sleeve');m.frustumCulled=false;return{g,p,q,h}};
  const wr=V3(...Q.wr),fx=V3(...Q.fx),L1=.325,L2=.292,HOME=[Math.PI-.40,.40],hs=[0,1].map(i=>{const o=new T.Group(),m=add(hg.clone(),'skin',o);m.morphTargetInfluences=[0];m.frustumCulled=false;o.matrixAutoUpdate=false;G.add(o);return{i,o,m,s:i?1:-1,sh:V3(...Q.sh[i]),psi:HOME[i],mat:HOME[i],t:1,a:0,b:0,open:0,sl:sleeve(i),E:V3(0,0,0)}});
  // a watch on the left wrist
  {const w=new T.Group(),st=add(new T.TorusGeometry(.0282,.0042,10,40),'watch',w);st.scale.set(1,.82,2.1);const c=add(new T.CylinderGeometry(.0185,.0195,.0085,36),'watch',w);c.position.y=.0262;const d=add(new T.CircleGeometry(.0158,36),'dial',w);d.rotation.x=-Math.PI/2;d.position.y=.0307;const z=fx.clone().negate(),y=V3(1,.10,.25).addScaledVector(z,-V3(1,.10,.25).dot(z)).normalize(),x=y.clone().cross(z);w.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z));w.position.copy(wr).addScaledVector(fx,-.016);hs[1].o.add(w);hs[1].w=w;hs[1].w0=w.position.clone()}
  const LFT=V3(.020,0,.022),LIM=.74,A=V3(0,0,0),b_=new T.Matrix4(),r_=V3(0,0,0),t_=V3(0,0,0),O=V3(0,0,0),W=V3(0,0,0),X=V3(0,0,0),tan=V3(0,0,0),n1=V3(0,0,0),n2=V3(0,0,0),pt=Array.from({length:NR},()=>V3(0,0,0)),tn=Array.from({length:NR},()=>V3(0,0,0));
  const bez=(a,b,c,t,o)=>o.set(0,0,0).addScaledVector(a,(1-t)*(1-t)).addScaledVector(b,2*t*(1-t)).addScaledVector(c,t*t);
  // when the wheel is held still, turned or not, the hands come back to a quarter to three, one after the other
  let last=0,calm=0;function step(dt,phi){const rate=Math.abs(phi-last)/Math.max(dt,1e-3);last=phi;calm=rate<.9?calm+dt:0;
    for(const h of hs){const o=hs[1-h.i];
      if(h.t<1){h.t=Math.min(1,h.t+dt/h.T);const k=sm(h.t);h.psi=h.a+(h.b-h.a)*k;h.open=Math.sin(Math.PI*Math.min(1,h.t*1.02))**.7;if(h.t>=1){h.mat=h.psi+phi;h.open=0}}
      else{h.psi=h.mat-phi;let d=h.psi-HOME[h.i];h.open*=Math.exp(-dt*14);const over=Math.abs(d)>1.36;if(over){d=Math.sign(d)*1.36;h.psi=HOME[h.i]+d}
        // the wheel has carried the hand too far: take it again on the other side, one hand at a time
        if(Math.abs(d)>LIM&&o.t>=1&&o.open<.2){h.t=0;h.T=rate>6?.17:.24;h.a=h.psi;h.b=HOME[h.i]-Math.sign(d)*.50}
        else if(calm>.16&&Math.abs(d)>.16&&o.t>=1&&o.open<.12){h.t=0;h.T=.24+.12*Math.min(1,Math.abs(d));h.a=h.psi;h.b=HOME[h.i];calm=.08}
        else if(over){h.mat=h.psi+phi;h.open=Math.max(h.open,.3)}}
      const c=Math.cos(h.psi),s=Math.sin(h.psi);r_.set(0,0,0).addScaledVector(YL,c).addScaledVector(UP,s);t_.set(0,0,0).addScaledVector(YL,-s).addScaledVector(UP,c).multiplyScalar(h.i?1:-1);O.copy(CW).addScaledVector(r_,RW);h.o.matrix.makeBasis(r_,t_,AX).setPosition(O);h.o.matrixWorldNeedsUpdate=true;h.m.morphTargetInfluences[0]=h.open;if(h.w)h.w.position.copy(h.w0).addScaledVector(LFT,h.open);
      W.copy(wr).addScaledVector(LFT,h.open).applyMatrix4(h.o.matrix);X.copy(fx).transformDirection(h.o.matrix);arm(h)}}
  function arm(h){const S0=h.sh,S=V3(S0.x+.055,S0.y-h.s*.004,S0.z-.012),d=W.clone().sub(S),D=Math.min(d.length(),L1+L2-.004);d.normalize();const a=(L1*L1-L2*L2+D*D)/(2*D),hh=Math.sqrt(Math.max(0,L1*L1-a*a)),pole=V3(-.25,h.s*.62,-.80);pole.addScaledVector(d,-pole.dot(d)).normalize();const E=S.clone().addScaledVector(d,a).addScaledVector(pole,hh),bi=pole.clone().negate();
    // centre line: shoulder, rounded elbow, wrist
    const e1=E.clone().sub(S).normalize(),e2=W.clone().sub(E).normalize(),R=.075,P1=E.clone().addScaledVector(e1,-R),P2=E.clone().addScaledVector(e2,R),start=S0.clone().addScaledVector(e1,-.02),C1=W.clone().addScaledVector(X,-.066),end=W.clone().addScaledVector(X,-.034),l=[start.distanceTo(P1),R*1.75,P2.distanceTo(C1),C1.distanceTo(end)],T_=l[0]+l[1]+l[2]+l[3];
    for(let i=0;i<NR;i++){let q=i/(NR-1)*T_;const o=pt[i];if(q<=l[0])o.lerpVectors(start,P1,q/l[0]);else if((q-=l[0])<=l[1])bez(P1,E,P2,q/l[1],o);else if((q-=l[1])<=l[2])o.lerpVectors(P2,C1,q/l[2]);else o.lerpVectors(C1,end,Math.min(1,(q-l[2])/l[3]))}
    for(let i=0;i<NR;i++)tn[i].copy(pt[Math.min(NR-1,i+1)]).sub(pt[Math.max(0,i-1)]).normalize();n1.copy(bi).addScaledVector(tn[0],-bi.dot(tn[0])).normalize();
    const p=h.sl.p,q=h.sl.q,H=h.sl.h,bend=cl(1.15-e1.dot(e2),.25,1.3),st=NA+1;
    for(let i=0;i<NR;i++){n1.addScaledVector(tn[i],-n1.dot(tn[i])).normalize();n2.crossVectors(tn[i],n1);const u=i/(NR-1);let r=u<.5?.074-.022*sm(u/.5):.052-.0125*sm((u-.5)/.5);r+=.004*Math.exp(-(((u-.60)/.12)**2));const cuff=u>.945;if(cuff)r=.0385+(u>.985?-.006:0);const e=Math.exp(-(((u-.5)/.14)**2));
      for(let j=0;j<st;j++){const k=i*st+j,a=j/NA*Math.PI*2,c=Math.cos(a),s=Math.sin(a),v=r+(cuff?.0008*Math.cos(j/NA*Math.PI*2*15):H[k]*(1+(bend-.6)*e))-e*c*.006*bend,o=pt[i],f=k*3,rx=v*c,ry=v*s*(u>.8?.94:1);p[f]=o.x+n1.x*rx+n2.x*ry;p[f+1]=o.y+n1.y*rx+n2.y*ry;p[f+2]=o.z+n1.z*rx+n2.z*ry}}
    for(let i=0;i<NR;i++)for(let j=0;j<st;j++){const k=(i*st+j)*3,a=(Math.max(0,i-1)*st+j)*3,b=(Math.min(NR-1,i+1)*st+j)*3,c=(i*st+(j?j-1:NA-1))*3,d2=(i*st+(j<NA?j+1:1))*3,ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2],vx=p[d2]-p[c],vy=p[d2+1]-p[c+1],vz=p[d2+2]-p[c+2];let x=vy*uz-vz*uy,y=vz*ux-vx*uz,z=vx*uy-vy*ux;const m=Math.hypot(x,y,z)||1;q[k]=x/m;q[k+1]=y/m;q[k+2]=z/m}
    h.sl.g.attributes.position.needsUpdate=h.sl.g.attributes.normal.needsUpdate=true}
  const reset=phi=>{for(const h of hs){h.t=1;h.open=0;h.psi=HOME[h.i];h.mat=h.psi+phi}};reset(0);step(.016,0);
  let inn=null;const show=v=>{if(v===inn)return;inn=v;for(const m of all)m.material=M[m.userData.k][v?0:1];head.visible=!v};show(false);
  return{G,step,reset,show,head,hs}}
