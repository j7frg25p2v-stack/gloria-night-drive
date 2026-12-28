// The camera: light in the fog, glare, motion blur, exposure, film. Everything the lens and the air add to the picture.
import * as T from 'three';
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export const NL=8;
export function makePost(r,GL,U,noiseT,low){
  const H=T.HalfFloatType,rt=(w,h,o={})=>new T.WebGLRenderTarget(w,h,{type:H,format:T.RGBAFormat,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false,generateMipmaps:false,...o});
  const cam=new T.OrthographicCamera(-1,1,1,-1,0,1),q=new T.Mesh(new T.PlaneGeometry(2,2)),S=new T.Scene();q.frustumCulled=false;S.add(q);
  const mk=(u,f)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:f,depthTest:false,depthWrite:false,toneMapped:false,blending:T.NoBlending});
  const run=(m,t)=>{q.material=m;r.setRenderTarget(t);r.render(S,cam)};
  const C={iVP:{value:new T.Matrix4()},pVP:{value:new T.Matrix4()},eye:{value:new T.Vector3()},tD:{value:null},tA:{value:null},time:{value:0},res:{value:new T.Vector2()}};
  const POS='vec3 wpos(vec2 u,float z){vec4 p=iVP*vec4(u*2.-1.,z*2.-1.,1.);return p.xyz/p.w;}';
  // ---- air: exact integral of a point light along the ray for every street lamp, a short march for the headlights
  const vU={...U,...C,VL:{value:Array.from({length:NL},()=>new T.Vector4())},air:{value:.05},hair:{value:.004},lampC:{value:new T.Vector3(1,.72,.40)}};
  const vol=mk(vU,`varying vec2 v;uniform sampler2D tD;uniform mat4 iVP;uniform vec3 eye,lampC;uniform vec4 VL[${NL}];uniform float air,hair,time;${GL}\n${POS}
void main(){float z=texture2D(tD,v).r;vec3 w=wpos(v,z),rd=w-eye;float D=length(rd);rd/=D;D=min(D,320.);vec3 c=vec3(0.);
for(int i=0;i<${NL};i++){vec4 L=VL[i];if(L.w<.001)continue;vec3 q=L.xyz-eye;float b=dot(q,rd),h=sqrt(max(dot(q,q)-b*b,0.)+.012);float I=(atan((D-b)/h)+atan(b/h))/h;float t=clamp(b,0.,D),y=eye.y+rd.y*t-L.y;I*=mix(.16,1.,1.-sst(-3.5,.5,y))*exp(-max(t,0.)*fogD*1.15-h*.055);c+=lampC*L.w*I*air;}
if(beam>0.&&hair>0.){for(int i=0;i<2;i++){vec3 L=carP+vec3(0.,.65,0.)+vec3(-carF.z,0.,carF.x)*(i==0?.53:-.53)+carF*.12,q=L-eye;float k=pow(max(dot(carF,-normalize(q)),0.),9.);if(k<.002)continue;float b=dot(q,rd),h=sqrt(max(dot(q,q)-b*b,0.)+.004);c+=vec3(1.,.92,.78)*k*beam*(atan((D-b)/h)+atan(b/h))/h*exp(-max(b,0.)*fogD)*hair*9.;}float D2=min(D,46.),j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453),s=0.,t0=0.;for(int i=0;i<${low?7:12};i++){float k=(float(i)+j)/${low?7:12}.,t=k*k*D2,dt=t-t0;t0=t;vec3 p=eye+rd*t;float n=nzv(p.xz*.021+vec2(time*.012,p.y*.03),0)*.6+nzv(p.xz*.07+vec2(p.y*.11,-time*.03),1)*.4;s+=head(p)*dt*(.35+1.3*n)*(1.-sst(.2,2.6,p.y-carP.y));}c+=vec3(1.,.90,.72)*s*hair;}
gl_FragColor=vec4(c,1.);}`);
  // ---- glare
  const dn=mk({tA:{value:null},tB:{value:null},px:{value:new T.Vector2()},th:{value:0}},`varying vec2 v;uniform sampler2D tA,tB;uniform vec2 px;uniform float th;vec3 s(vec2 o){vec3 c=texture2D(tA,v+o*px).rgb;if(th>0.){c+=texture2D(tB,v+o*px).rgb;c=min(c,vec3(24.));float m=max(c.r,max(c.g,c.b));c*=m*m/(m*m+th*th);}return c;}
void main(){vec3 c=s(vec2(0.))*.25+(s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)))*.125+(s(vec2(-2.,0.))+s(vec2(2.,0.))+s(vec2(0.,-2.))+s(vec2(0.,2.)))*.0625;gl_FragColor=vec4(c,1.);}`);
  const up=mk({tA:{value:null},tB:{value:null},px:{value:new T.Vector2()},k:{value:.6}},`varying vec2 v;uniform sampler2D tA,tB;uniform vec2 px;uniform float k;void main(){vec3 c=texture2D(tA,v).rgb*4.;for(int i=0;i<4;i++){float a=float(i)*1.5708;vec2 d=vec2(cos(a),sin(a));c+=texture2D(tA,v+d*px).rgb*2.+texture2D(tA,v+(d+vec2(-d.y,d.x))*px).rgb;}gl_FragColor=vec4(c/16.*k+texture2D(tB,v).rgb,1.);}`);
  const st=mk({tA:{value:null},px:{value:new T.Vector2()}},`varying vec2 v;uniform sampler2D tA;uniform vec2 px;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-9;i<=9;i++){float f=float(i),g=exp(-abs(f)*.26);c+=texture2D(tA,v+vec2(f*2.4,0.)*px).rgb*g;w+=g;}c/=w;float m=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*sst0(m),1.);}`.replace('void main','float sst0(float m){return m/(m+.35);}void main'));
  const loq=mk({tA:{value:null},px:{value:new T.Vector2()}},`varying vec2 v;uniform sampler2D tA;uniform vec2 px;void main(){vec3 m=vec3(0.);for(int i=0;i<8;i++){float a=float(i)*2.4;m+=min(texture2D(tA,v+px*vec2(cos(a),sin(a))*sqrt(float(i)+.5)*2.1).rgb,vec3(5.));}gl_FragColor=vec4(m*.125,1.);}`);
  // specks, dried drops and wiper arcs on the windscreen, slightly out of focus
  const dirtC=document.createElement('canvas');dirtC.width=1024;dirtC.height=640;{const out=dirtC.getContext('2d');out.fillStyle='#000';out.fillRect(0,0,1024,640);let s=99;const R=()=>(s=(s*16807)%2147483647)/2147483647;
    // every layer is drawn sharp once and blurred once: blurring each stroke would take many seconds
    const layer=(b,f)=>{const c=document.createElement('canvas');c.width=1024;c.height=640;f(c.getContext('2d'));out.filter=`blur(${b}px)`;out.drawImage(c,0,0);out.filter='none'};
    layer(1.1,g=>{for(let i=0;i<2600;i++){const x=R()*1024,y=R()*640,e=Math.min(x,1024-x,y*1.4)/150,a=(.10+.5*R()**3)*(e<1?1.5:1);g.fillStyle=`rgba(255,255,255,${a})`;g.beginPath();g.ellipse(x,y,.5+R()**3*2.6,.5+R()**3*3.4,R(),0,7);g.fill()}});
    layer(2.2,g=>{for(const[cx,cy]of[[250,700],[640,720]])for(let i=0;i<46;i++){const q=150+R()*430,a=3.4+R()*2.2;g.strokeStyle=`rgba(255,255,255,${.02+.06*R()**2})`;g.lineWidth=.6+R()*5*R();g.beginPath();g.arc(cx,cy,q,a,a+.25+R()*1.1);g.stroke()}});
    layer(14,g=>{for(let i=0;i<60;i++){const x=R()*1024;g.fillStyle=`rgba(255,255,255,${.03+.05*R()})`;g.beginPath();g.ellipse(x,R()<.5?R()*46:640-R()*70,40+R()*90,10+R()*26,0,0,7);g.fill()}})}
  // laminated glass: a star of rays and broken rings round the blow
  const crC=document.createElement('canvas');crC.width=crC.height=1024;{const g=crC.getContext('2d');let s=1234;const R=()=>(s=(s*16807)%2147483647)/2147483647;g.fillStyle='#000';g.fillRect(0,0,1024,1024);const ray=(a,r0,r1,w,k)=>{let x=512+Math.cos(a)*r0,y=512+Math.sin(a)*r0,r=r0;g.beginPath();g.moveTo(x,y);while(r<r1){r+=10+R()*26;a+=(R()-.5)*.075;x=512+Math.cos(a)*r;y=512+Math.sin(a)*r;g.lineTo(x,y);if(R()<.10&&k){const m=g.lineWidth;ray(a+(R()<.5?-1:1)*(.25+R()*.4),r,r+40+R()*150,w*.6,0);g.beginPath();g.moveTo(x,y)}}g.lineWidth=w;g.strokeStyle=`rgba(255,255,255,${.55+.45*R()})`;g.stroke()};const A=[];for(let i=0;i<26;i++){const a=i/26*6.283+(R()-.5)*.2;A.push(a);ray(a,4,150+R()**.7*430,1.1+R()*1.5,1)}
    for(let q=0;q<11;q++){const r=16+q*q*2.6+q*11;for(let i=0;i<26;i++)if(R()<.80-q*.05){const a=A[i],b=A[(i+1)%26]+(i===25?6.283:0),m=(a+b)/2,j=.86+.2*R();g.lineWidth=.8+R()*1.3;g.strokeStyle=`rgba(255,255,255,${.35+.5*R()})`;g.beginPath();g.moveTo(512+r*Math.cos(a),512+r*Math.sin(a));g.lineTo(512+r*j*Math.cos(m),512+r*j*Math.sin(m));g.lineTo(512+r*1.02*Math.cos(b),512+r*1.02*Math.sin(b));g.stroke()}}const l=g.createRadialGradient(512,512,0,512,512,44);l.addColorStop(0,'rgba(255,255,255,.95)');l.addColorStop(.4,'rgba(255,255,255,.5)');l.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=l;g.fillRect(460,460,104,104)}
  const crT=new T.CanvasTexture(crC);crT.anisotropy=8;
  const dirtT=new T.CanvasTexture(dirtC);dirtT.anisotropy=4;
  const fU={...C,tV:{value:null},tB:{value:null},tW:{value:null},tS:{value:null},tN:{value:dirtT},tC:{value:crT},crack:{value:new T.Vector4()},shut:{value:.5},exp:{value:1},bl:{value:.10},hal:{value:.06},stk:{value:.05},cab:{value:0},cI:{value:new T.Matrix4()},grain:{value:.05},vig:{value:.42},sat:{value:.95},shT:{value:new T.Vector3(1,1,1)},hiT:{value:new T.Vector3(1,1,1)},lift:{value:0},con:{value:1},dirt:{value:1},shp:{value:.25},tL:{value:null},ao:{value:1},loc:{value:1},pl:{value:new T.Vector2(.1,2600)}};
  const fin=mk(fU,`varying vec2 v;uniform sampler2D tA,tD,tV,tB,tW,tS,tN,tC,tL;uniform float ao,loc;uniform vec2 pl;uniform vec4 crack;uniform mat4 iVP,pVP,cI;uniform vec3 eye,shT,hiT;uniform vec2 res;uniform float shut,exp_,bl,hal,stk,cab,grain,vig,sat,time,lift,con,dirt,shp;\n${POS}
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
// shade in the creases and local contrast are taken from the lens of Fuji Drift, (c) 2026 Diffusion Studio Inc., MIT, see licenses/fuji-drift.txt
float zd(vec2 u){return pl.x*pl.y/(pl.y-(pl.y-pl.x)*texture2D(tD,u).r);}
float cav(float m,vec2 o){vec2 g=(m-vec2(zd(v+o),zd(v-o)))/max(.05,min(.68,m*.009));g=clamp(g,-1.,1.)*(1.-smoothstep(1.,6.,abs(g)));return max(0.,g.x+g.y-.1);}
float gr(vec2 p){return h1(p)+h1(p+17.7)+h1(p+41.3)-1.5;}
vec3 rh(vec3 c){return c/(1.+max(c.r,max(c.g,c.b)));}
vec3 film(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 c=v-.5;float asp=res.x/res.y,r2=dot(c*vec2(min(asp,1.6)/1.3,1.),c*vec2(min(asp,1.6)/1.3,1.));
 float z=texture2D(tD,v).r;vec4 a=texture2D(tA,v);vec3 w=wpos(v,z);vec4 pp=pVP*vec4(w,1.);vec2 vel=(v-(pp.xy/pp.w*.5+.5))*shut;float vl=length(vel*vec2(asp,1.));if(vl>.05)vel*=.05/vl;vec3 col=a.rgb;
 float j=h1(gl_FragCoord.xy+fract(time)*61.)-.5;
 if(a.a>.5&&vl>.0006){vec3 s=vec3(0.);float k=0.;for(int i=0;i<${low?6:10};i++){vec2 u=v+vel*((float(i)+.5+j)/${low?6:10}.-.5);vec4 t=texture2D(tA,u);float q=t.a>.5?1.:.02;s+=min(t.rgb,vec3(12.))*q;k+=q;}col=mix(a.rgb,s/k,smoothstep(.86,.99,a.a));}
 if(shp>.001){vec2 e=1./res;vec3 n=rh(texture2D(tA,v+vec2(0.,e.y)).rgb),s=rh(texture2D(tA,v-vec2(0.,e.y)).rgb),q=rh(texture2D(tA,v+vec2(e.x,0.)).rgb),u=rh(texture2D(tA,v-vec2(e.x,0.)).rgb),m=rh(a.rgb),mn=min(m,min(min(n,s),min(q,u))),mx=max(m,max(max(n,s),max(q,u)));float am=shp*(1.-smoothstep(.002,.012,vl*step(.5,a.a)));vec3 k=clamp(m+(m*4.-n-s-q-u)*am,mn*.92,mx*1.04+.002);float o=max(k.r,max(k.g,k.b));col=mix(col,k/max(1.-o,.02),step(.0001,am));}
 {float dm=zd(v);if(ao>.01&&dm<95.&&dm>1.35){vec2 e=clamp(105./dm,2.,13.)/res;float o=${low?'1.9*(cav(dm,vec2(e.x,e.y*.35))+cav(dm,vec2(-e.x*.35,e.y)))':'cav(dm,vec2(e.x,0.))+cav(dm,vec2(0.,e.y))+cav(dm,.58*e)+cav(dm,vec2(-.58,.58)*e)'};col*=1.-min(.46,.13*o)*ao*(1.-smoothstep(55.,95.,dm));}
 if(loc>.001){vec3 mn=texture2D(tL,v).rgb,dt=col-mn;col+=clamp(dt*.18*loc,-.15*col,.03+.085*col)*smoothstep(.0,.3,a.a);}}
 vec3 air=texture2D(tV,v).rgb,wide=texture2D(tW,v).rgb,tight=texture2D(tB,v).rgb;col+=air;
 if(cab>.5&&a.a>.5){vec3 o=(cI*vec4(eye,1.)).xyz,d=normalize((cI*vec4(w-eye,0.)).xyz);float dn=.37*d.x+.83*d.z,t=(1.142-(.37*o.x+.83*o.z))/dn;vec3 h=o+d*t;if(t>0.&&t<3.){float m=smoothstep(.70,.60,abs(h.y))*smoothstep(1.06,1.,h.x)*smoothstep(.08,.16,h.x);float k=texture2D(tN,vec2(h.y/1.4+.5,(1.05-h.x)/.92)).r*m*dirt;col=col*(1.-.22*k)+(wide*1.5+air*.45+tight*.12)*k;if(crack.w>0.){vec2 q=vec2(h.y,h.x)-crack.xy;float r=length(q),sh=1.-smoothstep(crack.w*.75,crack.w,r);float ck=texture2D(tC,q*.62+.5).r*sh*m;col=mix(col,col*.35+wide*2.2+air*1.0+tight*.5+vec3(.045,.048,.052)/max(exp_,.5),ck);}}}
 col=col+tight*bl+wide*hal*vec3(1.25,.80,.55)+texture2D(tS,v).rgb*stk*vec3(1.,.82,.62);
 col*=exp_*(1.-vig*pow(r2*2.,1.15));
 col=film(col);float l=dot(col,vec3(.26,.64,.10));col=mix(vec3(l),col,sat);col*=mix(shT,hiT,smoothstep(.02,.55,l));col=col*(1.-lift)+lift;col=mix(col,col*col*(3.-2.*col),con);
 col=mix(col*12.92,1.055*pow(max(col,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,col));
 l=dot(col,vec3(.3,.6,.1));vec2 gp=floor(gl_FragCoord.xy/max(res.y/900.,1.));float g=gr(gp+fract(time*7.13)*517.);col+=g*grain*mix(.55,1.,1.-abs(l*2.-.75))*vec3(1.,.96,1.05)+(h1(gl_FragCoord.xy+fract(time)*91.)-.5)/255.;
 gl_FragColor=vec4(col,1.);}`.replace(/exp_/g,'expo'));fU.expo=fU.exp;
  let A=null,V=null,B=[],Sr=null,Lq=null,W=0,Hh=0;const P={aa:4,setAA(n){if(n!==P.aa){P.aa=n;P.free()}},ok:!!(r.extensions.get('EXT_color_buffer_float')||r.extensions.get('EXT_color_buffer_half_float')),air:vU,look:fU,shared:C};
  P.size=(w,h)=>{w=Math.max(8,w|0);h=Math.max(8,h|0);if(w===W&&h===Hh)return;P.free();W=w;Hh=h;A=rt(w,h,{samples:P.aa,depthBuffer:true});A.depthTexture=new T.DepthTexture(w,h,T.UnsignedIntType);A.depthTexture.minFilter=A.depthTexture.magFilter=T.NearestFilter;const k=low?3:2;V=rt(w/k|0,h/k|0);let bw=w>>1,bh=h>>1;if(low){bw>>=1;bh>>=1}for(let i=0;i<(low?5:6);i++){B.push([rt(bw,bh),rt(bw,bh)]);bw=Math.max(2,bw>>1);bh=Math.max(2,bh>>1)}Sr=rt(B[1][0].width,B[1][0].height);Lq=rt(w>>2,h>>2);C.res.value.set(w,h);P.fresh=true};
  P.free=()=>{A?.depthTexture?.dispose();for(const t of[A,V,Sr,Lq,...B.flat()])t?.dispose();A=V=Sr=Lq=null;B=[];W=Hh=0};
  const vp=new T.Matrix4(),old=new T.Matrix4();
  P.render=(scene,cm,dt,time,shutter=.012)=>{r.setRenderTarget(A);r.clear();r.render(scene,cm);const au=r.autoClear;r.autoClear=false;cm.updateMatrixWorld();vp.multiplyMatrices(cm.projectionMatrix,cm.matrixWorldInverse);C.iVP.value.copy(vp).invert();C.pVP.value.copy(P.fresh?vp:old);P.fresh=false;old.copy(vp);C.eye.value.copy(cm.position);fU.pl.value.set(cm.near,cm.far);C.time.value=time%1000;C.tD.value=A.depthTexture;C.tA.value=A.texture;fU.shut.value=Math.min(1,shutter/Math.max(dt,.004));
    run(vol,V);const u=dn.uniforms;u.tA.value=A.texture;u.tB.value=V.texture;u.th.value=.55;u.px.value.set(1/B[0][0].width*.5,1/B[0][0].height*.5);run(dn,B[0][0]);u.th.value=0;for(let i=1;i<B.length;i++){u.tA.value=B[i-1][0].texture;u.px.value.set(.5/B[i][0].width,.5/B[i][0].height);run(dn,B[i][0])}
    loq.uniforms.tA.value=A.texture;loq.uniforms.px.value.set(2.4/W,2.4/Hh);run(loq,Lq);fU.tL.value=Lq.texture;st.uniforms.tA.value=B[1][0].texture;st.uniforms.px.value.set(1/Sr.width,1/Sr.height);run(st,Sr);
    const e=up.uniforms;let last=B[B.length-1][0];for(let i=B.length-2;i>=0;i--){e.tA.value=last.texture;e.tB.value=B[i][0].texture;e.px.value.set(1/last.width,1/last.height);e.k.value=.85;run(up,B[i][1]);last=B[i][1]}
    fU.tV.value=V.texture;fU.tB.value=B[0][1].texture;fU.tW.value=B[Math.min(3,B.length-2)][1].texture;fU.tS.value=Sr.texture;run(fin,null);r.autoClear=au};
  return P}
