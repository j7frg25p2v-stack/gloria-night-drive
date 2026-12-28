// The car as a body on four springs: weight moves, tyres build their force over distance, the turbo and the gearbox push with a delay.
// SI units, forward +x, right +z, up +y. Rear drive only: VQ30DET, turbo V6, 270 PS, 4-speed automatic.
const G=9.81,cl=(v,a,b)=>v<a?a:v>b?b:v;
let M=1530,MS=1370,IZ=2650,IX=560,IY=2350,A=1.33,B=1.47,TR=.768,HG=.52,RW=.325,GR=[2.785,1.545,1,.694],FD=3.92,REV=2.27,WHL=A+B,FW=0;
// VQ30DET: 368 N·m at 3600 rpm, 270 PS (199 kW) at 6000 rpm
const tqG=r=>r<800?160:r<2000?160+(r-800)*.13:r<3600?316+52*Math.sin((r-2000)/1600*Math.PI/2):r<6000?368-52*((r-3600)/2400)**1.7:Math.max(0,316-(r-6000)*.22);
// VAZ-21179: 170 N·m at 3700 rpm, 122 PS (90 kW) at 5900 rpm, no turbo
const tqV=r=>r<800?72:r<1500?72+(r-800)*.082:r<3700?129.4+40.6*Math.sin((r-1500)/2200*Math.PI/2):r<5900?170-24.4*((r-3700)/2200)**1.6:Math.max(0,145.6-(r-5900)*.09);let tq=tqG;
const CX=1.45,BX=9.4,LR=.42; // tyre curve and relaxation length
let N0=M*G/4;
// outline of the body seen from above, wheels included: front corner, fender, door, rear fender, rear corner
const OUTG=[[2.27,.60],[2.12,.835],[1.40,1],[.45,.99],[-.50,.99],[-1.40,1],[-2.25,.835],[-2.50,.60]];
const OUTV=[[2.16,.60],[2.04,.80],[1.3175,1],[.45,.985],[-.50,.985],[-1.3175,1],[-2.06,.80],[-2.20,.60]];let OUT=OUTG;
// the car under the driver: Glorias with rear drive and a four-speed automatic, the Vesta with front drive and a variator (seven steps when they are chosen by hand)
const CAR={gloria:{M:1530,MS:1370,IZ:2650,IX:560,IY:2350,A:1.33,B:1.47,TR:.768,HG:.52,RW:.325,GR:[2.785,1.545,1,.694],FD:3.92,REV:2.27,FW:0,k:[25500,27000,2350,11500],cx:.42,top:4},vesta:{M:1290,MS:1150,IZ:2020,IX:450,IY:1820,A:1.07,B:1.565,TR:.755,HG:.545,RW:.306,GR:[3.55,2.25,1.62,1.23,.96,.76,.60],FD:3.88,REV:3.10,FW:1,k:[22500,20500,2050,9000],cx:.40,top:7}};
export class Phys{
  car(n){const c=CAR[n==='vesta'?'vesta':'gloria'];if(this.C_===c)return;this.C_=c;({M,MS,IZ,IX,IY,A,B,TR,HG,RW,GR,FD,REV,FW}=c);WHL=A+B;N0=M*G/4;OUT=c.FW?OUTV:OUTG;tq=c.FW?tqV:tqG;this.RW=RW;this.B=B;this.A=A;this.fwd=!!FW;this.cr=GR[0]*FD;if(this.k_)this.soft(this.k_)}
  constructor(T){this.T=T;this.car('gloria');this.mu=1;this.esc=1;this.soft(1);this.wide(.895);this.fix();this.reset(0)}
  // half width at the wheels
  wide(h){this.hw=h;this.out=OUT.flatMap(([x,y])=>{const v=y>.95?h*y:y;return[[x,-v],[x,v]]})}
  // what a crash leaves behind: power, bent steering, flat tyres
  fix(){this.pow=1;this.toe=0;this.flat=[0,0,0,0];this.dead=false;this.hits=[]}
  // 1 = stock springs, lower number of leans and dives for coilovers and air
  soft(k){const q=this.C_.k;this.k_=k;this.kf=q[0]*k;this.kr=q[1]*k;this.cf=this.cb=q[2]*Math.sqrt(k)*1.06;this.arb=(k>1.2?1.3:1)*q[3]}
  reset(s,lat=1.9){const p=this.T.at(s);Object.assign(this,{x:p.x-p.tz*lat,z:p.z+p.tx*lat,yaw:Math.atan2(p.tz,p.tx),vx:0,vy:0,w:0,om:0,d:0,dr:0,gas:0,brk:0,rpm:780,gear:1,sh:0,spin:0,hbt:0,lau:0,burn:0,boost:0,ax:0,ay:0,slipR:0,slipF:0,hit:0,scrape:0,rough:0,rev:false,hand:0,lat,s,hint:p.i,hz:0,hv:0,ph:0,pv:0,ro:0,rv:0,td:0,tv:0,bump:0,al:[0,0,0,0],N:[N0,N0,N0,N0],zg:[0,0,0,0],zl:[0,0,0,0],fresh:1,jolt:0,tc:1,free:0,lk:0,slipB:0,cr:GR[0]*FD})}
  step(dt,I){if(this.T.free)this.offF=this.T.off(this.x,this.z);const n=Math.max(1,Math.ceil(dt*480)),h=dt/n;this.hit=0;this.scrape=0;this.hits.length=0;for(let i=0;i<n;i++)this.sub(h,I);const q=this.T.find(this.x,this.z,this.hint);this.hint=q.i;this.s=q.s;this.lat=q.lat;return this}
  shift(d){if(this.rev||this.sh>.1)return false;const g=this.gear+d;if(g<1||g>this.C_.top)return false;if(d<0&&Math.abs(this.om*GR[g-1]*FD)*9.549>7300)return false;this.gear=g;this.sh=d>0?.30:.20;this.jolt=d;return true}
  sub(h,I){const T=this.T,v=this.vx,sp=Math.hypot(v,this.vy);
    let g=I.gas,b=I.brake;if(!this.rev&&b>.1&&g<.1&&sp<.8)this.rev=true;if(this.rev&&g>.1&&v>-.8)this.rev=false;if(this.rev){const t=g;g=b;b=t}
    // stability help: 1 full, .5 lets the tail step out, 0 none. The handbrake switches it off for a moment, so a slide is always a choice
    this.free=I.hand?1.3:Math.max(0,this.free-h);
    // a short tug starts a slide that the car helps to hold; a handbrake held longer lets go of every help, so the car can be spun right round
    const bs=sp>1.5?Math.abs(Math.atan2(this.vy,v)):0;this.hbt=I.hand?(this.hbt||0)+h:bs>.45&&sp>2.5&&this.spin>.3?this.hbt:0;this.spin=(this.spin||0)+cl(cl((this.hbt-.40)/.25,0,1)-(this.spin||0),-h*2.5,h*8);const sn=this.spin,es=this.esc*(this.free>0?.22:1)*(1-sn)*(1-.75*this.lau*cl((13-sp)/4,0,1));
    // floored from a standstill the rear wheels break loose; with the brake or handbrake held as well the car stays put and burns rubber
    if(sp<1.5&&g>.85&&!this.rev)this.lau=1;else if(g<.6)this.lau=Math.max(0,this.lau-h*4);const la=this.lau*(1-cl((sp-6)/7,0,1));
    const hold=g>.5&&(b>.3||I.hand)&&!this.rev&&sp<(this.burn>.5?4.5:2.2)?1:0;this.burn+=cl(hold-this.burn,-h*4,h*5);const bu=this.burn;
    if(g>.05&&!this.hand&&bu<.3&&(es>.3||Math.abs(I.steer)<.45)){const s=Math.max((this.om*RW-v)/Math.max(4,Math.abs(v)),es*(this.slipR-.10)*.8*(1-la))-la*1.7;this.tc+=(cl(1-(s-.16+.07*es)*(2.6+3.4*es),.30-.22*es,1)-this.tc)*h*(9+8*es);g*=this.tc}else this.tc+=(1-this.tc)*h*6;
    this.gas+=cl(g-this.gas,-h*6,h*(I.analog?8:3.0));this.brk+=cl(b-this.brk,-h*8,h*(I.analog?7:3.8));this.hand=I.hand&&this.burn<.5?1:0;
    // hands: the wheel is turned at a human speed, wide at walking pace, a few degrees on a fast road
    const v2=Math.max(sp*sp,9),mx0=cl(WHL*this.mu*9.7/v2*1.05+.10,.095,.61),mx=mx0+(.56-mx0)*sn*(mx0<.56?1:0),go=sp>3&&v>0,flow=go?Math.atan2(this.vy+A*this.w,Math.max(v,2)):0,slide=cl((Math.abs(flow)-.06)*9,0,1),tail=go?cl((Math.abs(Math.atan2(this.vy-B*this.w,Math.max(v,2)))-.075)*13,0,1):0,want=cl(I.steer*mx+flow*(.16+.74*tail)*(1-sn*(I.steer*flow<0||Math.abs(I.steer)<.05?1:.25)),-.63,.63),e=want-this.d,rm=(I.analog?2.3:.92)*(1+1.5*slide)*(e*this.d<0&&I.steer*this.d<=0?1.75:1)/(1+sp*.012);this.dr+=(cl(e*(I.analog?16:10),-rm,rm)-this.dr)*Math.min(1,h*22);this.d+=this.dr*h;
    const q=T.find(this.x,this.z,this.hint),i=q.i,lat=q.lat;this.hint=i;const wide=lat>0?T.wr[i]:T.wl[i],off=T.free?this.offF:Math.abs(lat)>wide+.2;this.rough=off?1:0;const mu=this.mu*(off?(this.mu<1?.86:.62):1.06);
    const cy=Math.cos(this.yaw),sy=Math.sin(this.yaw),cd=Math.cos(this.d),sd=Math.sin(this.d);
    // ---- road under each wheel, springs, dampers, anti-roll bars -> load on each tyre
    const PX=[A,A,-B,-B],PY=[-TR,TR,-TR,TR],N=this.N,zg=this.zg;let Fz=0,Mx=0,My=0;const zc=[0,0,0,0];
    for(let k=0;k<4;k++){const wx=this.x+cy*PX[k]-sy*PY[k],wz=this.z+sy*PX[k]+cy*PY[k],r=(T.bump?T.bump(wx,wz,this.mu<1)*(off?3.2:1):0);if(this.fresh)zg[k]=r;const fl=this.flat[k];const z0=zg[k];zg[k]+=(r-fl*(.034+.004*Math.sin(this.fa=(this.fa||0)+v*h*.8))-zg[k])*Math.min(1,h*Math.max(20,sp/.22));const vz=(zg[k]-z0)/h;
      // corner of the body above the wheel: up = heave - pitch*x - roll*y (pitch>0 nose down, roll>0 right side down)
      const zb=this.hz-this.ph*PX[k]-this.ro*PY[k],vb=this.hv-this.pv*PX[k]-this.rv*PY[k],c=zg[k]-zb,cv=vz-vb,K=k<2?this.kf:this.kr,C=k<2?this.cf:this.cb;zc[k]=c;let f=K*c+(c>.055?(c-.055)*90000:0)+(c<-.07?(c+.07)*60000:0)+C*(cv>0?.72:1.18)*cl(cv,-1.6,1.6);N[k]=f}
    this.fresh=0;const af_=this.arb*(zc[1]-zc[0]),ar_=this.arb*.55*(zc[3]-zc[2]);N[1]+=af_;N[0]-=af_;N[3]+=ar_;N[2]-=ar_;
    for(let k=0;k<4;k++){Fz+=N[k];My+=-N[k]*PX[k];Mx+=-N[k]*PY[k];N[k]=cl(N[k]+M*G*(k<2?B:A)/WHL/2,0,15000)}
    // ---- engine, converter, gearbox
    if(FW&&!this.rev){if(this.man)this.cr=GR[this.gear-1]*FD;else{const w=Math.max(.5,Math.abs(this.om))*9.549,g_=this.gas,want=Math.min(5850,1250+650*Math.min(1,g_*2)+(g_>.35?(g_-.35)/.65*(1500+2500*cl(v/24,0,1)):0)+v*14),q=cl(want/w,GR[6]*FD*.92,GR[0]*FD);this.cr+=cl(q-this.cr,-h*8,h*11)}}
    const r=this.rev?-REV:FW?this.cr/FD:GR[this.gear-1],wr=Math.abs(this.om*r*FD)*9.549,stall=860+(1650+1100*la)*this.gas*(sp<9?1:Math.max(0,1-(sp-9)/6));this.rpm+=cl((this.dead||this.off?Math.min(wr,900)*(sp>1&&!this.off?1:0):Math.max(wr,stall))-this.rpm,-h*(this.sh>0?5200:7000),h*9500);
    const full=cl((this.rpm-1750)/1500,0,1)*this.gas;this.boost+=(full-this.boost)*h*(full>this.boost?1.9+3*la:6);
    if(this.sh>0){this.sh-=h;if(this.sh<=0)this.jolt*=.999}else if(this.man||FW){}else if(!this.rev){const sl=Math.abs(this.slipR)>.25,up=2350+4050*this.gas**1.15;if(wr>(sl?(this.mu<1?5600:6650):up)&&this.gear<4){if(bu<.5||this.gear<2)this.shift(1)}else if(this.gear>1){const dn=wr*GR[this.gear-2]/GR[this.gear-1];if(dn<1450+2950*this.gas**1.4&&!sl||dn<1400)this.shift(-1)}}
    if(FW)this.boost=0;const lim=this.rpm>(FW?6350:6900)||this.dead||this.off?0:1,Te=(this.pow*tq(this.rpm)*(FW?1:.48+.52*this.boost)*(FW?this.gas**.7:this.gas)*lim-(1-this.gas)*(27+this.rpm*.0140)*(wr>1000?1:0))*(this.sh>0?.12:1),conv=wr<stall?1+.8*(1-wr/stall):1;
    // shafts, mounts and tyres are elastic: torque arrives with a small surge
    const Tw0=Te*conv*(1+.45*la)*r*FD*(FW?.74:.86),W=2*Math.PI*(this.sh>0?5.5:4.2);this.tv+=((Tw0-this.td)*W*W-2*.42*W*this.tv)*h;this.td+=this.tv*h;const Tw=this.td;
    const Ir=2.6+.22*(r*FD)**2,bT=this.brk*M*G*.98*this.mu*1.06,vf=FW?v*cd+(this.vy+A*this.w)*sd:v,Tb=(FW?bT*.74*RW*(1-bu*.9):bT*.245*RW*(1-bu)+this.hand*4800)*Math.sign(this.om||v),av=Math.max(Math.abs(vf),2.4),kr=(this.om*RW-vf)/av;this.lk+=((FW&&this.hand?1:0)-this.lk)*Math.min(1,h*13);
    // ---- tyres
    let Fx=0,Fy=0,Mz=0,Fr=0,sF=0,sR=0,sB=0;const lat_=Math.max(sp,.8)/LR*h,fbT=(FW?Math.min(bT*.24,(N[2]+N[3])*mu*.90):Math.min(bT*.77,(N[0]+N[1])*mu*.97))*Math.sign(v)*(Math.abs(v)>.12?1:0),low=cl(sp/2.2,0,1);
    for(let k=0;k<4;k++){const f=k<2,ux=v-this.w*PY[k],uy=this.vy+this.w*PX[k],a0=Math.atan2(uy,Math.max(Math.abs(ux),2.2))-(f?(this.d+this.toe)*(ux<-.5?-1:1):0);this.al[k]+=(a0-this.al[k])*Math.min(1,lat_);const a=cl(this.al[k],-1.4,1.4),n=N[k],D=mu*(1-.38*this.flat[k])*(f?.985:1.07)*n*(1-.075*(n/N0-1)),t=Math.tan(a);let X,Y;
      if(FW){if(f){const sr=Math.hypot(kr,t)+1e-6,F=D*1.02*(1-.13*cl(sr-.20,0,1))*Math.sin(CX*Math.atan((BX+.3)*sr)),Xw=F*kr/sr,Yw=-F*t/sr*Math.max(low,.0);Fr+=Xw;X=Xw*cd-Yw*sd;Y=Xw*sd+Yw*cd;sF=Math.max(sF,Math.abs(a));sR=Math.max(sR,Math.hypot(kr*(sp>1||Math.abs(this.om)>4?1:0),0))}
        else{const fb=fbT*n/Math.max(1,N[2]+N[3]),cap=Math.sqrt(Math.max(D*D-fb*fb,D*D*.08)),q=Math.hypot(ux,uy),lk=this.lk*cl(q/1.2,0,1);Y=-cap*Math.sin(CX*Math.atan((BX+.8)*t))*(1-.10*cl(Math.abs(a)-.2,0,1))*low*(1-lk);X=-fb*(1-lk);if(lk>0){const g_=D*.80*lk/Math.max(q,.3);X-=g_*ux;Y-=g_*uy}sB=Math.max(sB,Math.abs(a)*(sp>2?1:0),lk*cl(q/3,0,1))}}
      else if(f){const fb=fbT*n/Math.max(1,N[0]+N[1]),cap=Math.sqrt(Math.max(D*D-fb*fb,D*D*.10));Y=-cap*Math.sin(CX*Math.atan(BX*t))*(1-.10*cl(Math.abs(a)-.2,0,1))*low;X=-fb;const X1=X*cd-Y*sd,Y1=X*sd+Y*cd;X=X1;Y=Y1;sF=Math.max(sF,Math.abs(a))}
      else{const sr=Math.hypot(kr,t)+1e-6,F=D*1.03*(1-.34*sn*this.hand)*(1-.14*cl(sr-.22,0,1))*Math.sin(CX*Math.atan((BX+.5)*sr));X=F*kr/sr;Y=-F*t/sr*cl(sp/1.4,0,1);Fr+=X;sR=Math.max(sR,Math.hypot(kr*(sp>1||Math.abs(this.om)>4?1:0),a*(sp>2?1:0)))}
      Fx+=X;Fy+=Y;Mz+=PX[k]*Y-PY[k]*X}
    // locked rear wheels and a turned front: the nose digs in and the tail keeps swinging while the handbrake is held
    if(sn>0&&this.hand&&I.steer*this.w>0&&sp>1.6)Mz+=Math.sign(this.w)*sn*cl((2.75-Math.abs(this.w))*14000,0,11500)*Math.sqrt(mu)*cl(sp/4,0,1);
    if(es>0&&v>4){const be=Math.atan2(this.vy,v),lim=mu*G*.92/v,wr_=cl(v*Math.tan(this.d-be*.6)/(WHL*(1+v*v/620)),-lim,lim),e=this.w-wr_,over=e*this.w>0||Math.abs(be)>.10,m=(over?-e*10500:0)+Math.sign(be)*Math.max(0,Math.abs(be)-.055)*30000,c=cl(m*es,-7200*mu,7200*mu);Mz+=c;Fx-=Math.abs(c)*.16;this.ek=Math.max(this.ek||0,Math.abs(c)/(7200*mu))}this.ek=Math.max((this.ek||0)-h*2.4,es>.2&&!this.rev&&g<I.gas*.72&&sp>2?.6:0);
    this.slipF=sp>2?sF:0;this.slipR=sR;this.slipB=FW?sB:sR;const o0=this.om;this.om+=(Tw-Fr*RW)*h/Ir;const db=Tb*h/Ir;if(Tb&&Math.abs(db)>Math.abs(this.om))this.om=0;else this.om-=db;
    const drag=this.C_.cx*v*Math.abs(v)+(off?420:215)*Math.sign(v)*(Math.abs(v)>.2?1:0)+(off?26*v:0)+(this.mu<1?9*v:0)+(this.flat[0]+this.flat[1]+this.flat[2]+this.flat[3])*260*Math.sign(v)*(Math.abs(v)>.3?1:0),gr=M*G*this.slope(i);Fx-=drag+gr;
    if(bu>0){Fx=Fx*(1-bu*.93)-bu*v*2600;if(sp<4)Fy*=1-bu*.55}const ax=Fx/M,ay=Fy/M;this.vx+=(ax+this.w*this.vy)*h;this.vy+=(ay-this.w*this.vx)*h;this.w+=Mz/IZ*h;
    // help for keyboard and thumbs: a slide stops growing past about 28 degrees
    if(v>3&&sn<.95){const be=Math.atan2(this.vy,v),ex=Math.abs(be)-.48;if(ex>0&&this.w*be<0)this.w*=1-Math.min(.5,h*(7+26*ex)*(ex>.12?1.5:1))*(1-sn);if(ex>0&&!this.hand){const k=Math.min(1,ex*2.2)*h*3.2;this.vy-=this.vy*k*.5;this.vx+=Math.abs(this.vy)*k*.32}}
    if(sp<3){const t=cl((3-sp)/2,0,1)*h*14;this.w+=(this.vx*Math.tan(this.d)/WHL-this.w)*Math.min(1,t);this.vy+=(this.w*B-this.vy)*Math.min(1,t);if(this.gas<.05&&Math.abs(this.vx)<.25){this.vx*=1-Math.min(1,h*8);if(this.brk>.1||this.hand)this.vx=0}}
    this.w*=1-h*(.25+(this.hand?0:2.4*slide*(1-.65*this.gas)));this.ax+=(ax-this.ax)*h*14;this.ay+=(ay-this.ay)*h*14;
    // ---- the body answers: heave, dive, squat, lean. A part of the push goes straight through the links
    const FxT=Fx+drag*.4;this.hv+=(Fz/MS)*h;this.hz+=this.hv*h;this.pv+=((My-FxT*HG*.78)/IY)*h;this.ph+=this.pv*h;this.rv+=((Mx-Fy*HG*.86)/IX)*h;this.ro+=this.rv*h;
    this.hz=cl(this.hz,-.09,.09);this.ph=cl(this.ph,-.09,.09);this.ro=cl(this.ro,-.13,.13);
    this.x+=(this.vx*cy-this.vy*sy)*h;this.z+=(this.vx*sy+this.vy*cy)*h;this.yaw+=this.w*h;
    // steel rail: the corner that reaches it first takes the blow, the rest of the car swings round it
    const nx=-T.tz[i],nz=T.tx[i],l2=(this.x-T.x[i])*nx+(this.z-T.z[i])*nz;let bo=0,C=null,sg=1,cj=0,cm=0,q2=(i+2)%T.N,q0=(i-2+T.N)%T.N,B0=l2>0?T.br:T.bl,D0=l2>0?T.rr:T.rl;const a0=(this.x-T.x[i])*T.tx[i]+(this.z-T.z[i])*T.tz[i];
    const tc=T.free?T.touch(this.out,this.x,this.z,cy,sy,this.hw-.035):null;if(tc){bo=tc.bo;C=[tc.c,tc.rx,tc.rz]}
    if(!T.free&&Math.abs(l2)>Math.min(B0[i],B0[q2],B0[q0])-3.4)for(const c of this.out){const rx=cy*c[0]-sy*c[1],rz=sy*c[0]+cy*c[1],al=a0+rx*T.tx[i]+rz*T.tz[i],l=l2+rx*nx+rz*nz-T.k[i]*al*al*.5;if(l*l2<0)continue;
      // the rail between two posts is a straight line that may run at an angle to the road
      const u=al/T.ds,f=Math.floor(u),w=u-f,j=((i+f)%T.N+T.N)%T.N,e=(j+1)%T.N,b0=B0[j]+D0[j],b1=B0[e]+D0[e],m=(b1-b0)/T.ds,o=(Math.abs(l)-b0-(b1-b0)*w)/Math.sqrt(1+m*m)+.045;if(o>bo){bo=o;C=[c,rx,rz];sg=l>0?1:-1;cj=w>.5?e:j;cm=m}}
    if(C){const[c,rx,rz]=C,cs=1/Math.sqrt(1+cm*cm),Nx=tc?tc.Nx:(nx*sg-T.tx[i]*cm)*cs,Nz=tc?tc.Nz:(nz*sg-T.tz[i]*cm)*cs;this.x-=Nx*bo;this.z-=Nz*bo;let wx=this.vx*cy-this.vy*sy,wz=this.vx*sy+this.vy*cy;const cr=tc&&tc.car?tc:null,ca_=cr&&cr.car,cx=wx-this.w*rz-(cr?ca_.vx-ca_.w*cr.qz:0),cz=wz+this.w*rx-(cr?ca_.vz+ca_.w*cr.qx:0),vn=cx*Nx+cz*Nz;
      if(vn>0){const rn=rx*Nz-rz*Nx,im=cr?1/ca_.M+(cr.qx*Nz-cr.qz*Nx)**2/ca_.I:0,J=(1+(vn>3?.07:.22))*vn/(1/M+rn*rn/IZ+im),tx=Nz*sg,tz=-Nx*sg,vt=cx*tx+cz*tz,rt=rx*tz-rz*tx,Jt=cl(vt/(1/M+rt*rt/IZ+im),-.26*J,.26*J)+cl(vt,-1,1)*M*h*.7,Fx=-Nx*J-tx*Jt,Fz=-Nz*J-tz*Jt;wx+=Fx/M;wz+=Fz/M;this.w+=(rx*Fz-rz*Fx)/IZ;if(cr)T.shove(cr,-Fx,-Fz,vn);const ux=this.vx,uy=this.vy;this.vx=wx*cy+wz*sy;this.vy=-wx*sy+wz*cy;this.w=cl(this.w,-4.5,4.5);
        const dx=this.vx-ux,dy=this.vy-uy;this.pv-=dx*.045;this.rv-=dy*.075;this.hv+=vn*.025;if(vn>2)this.om=this.vx/RW;const vh=cr?vn*1.35*ca_.M/(M+ca_.M):vn;this.hit=Math.max(this.hit,vh);this.hits.push({x:c[0],y:c[1],vn:vh,nx:Nx*cy+Nz*sy,ny:-Nx*sy+Nz*cy,vt:Math.abs(vt),dx,dy,rs:tc?0:sg,ri:cj,k:tc?tc.k:0})}
      this.scrape=Math.max(this.scrape,cl(sp/25,0,1));this.side=-Math.sign(c[1])}
  }
  slope(i){const T=this.T;if(T.free)return T.grad(this.x,this.z,this.yaw);const j=(i+1)%T.N,d=Math.cos(this.yaw)*T.tx[i]+Math.sin(this.yaw)*T.tz[i];return(T.y[j]-T.y[i])/T.ds*d}
  get kmh(){return Math.hypot(this.vx,this.vy)*3.6}
  get drift(){return this.vx>4?Math.atan2(this.vy,this.vx)*57.3:0}
}
