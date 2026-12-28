// The loop: 2.4 km of two-lane road through a forest, with a paved lay-by for donuts. Plain numbers, no graphics.
const P=[[-340,-8],[-200,0],[-60,0],[80,0],[190,6],[280,38],[330,105],[322,180],[262,228],[190,214],[140,168],[86,150],[38,182],[26,244],[62,300],[62,362],[8,404],[-62,392],[-112,342],[-124,276],[-170,226],[-240,222],[-300,250],[-368,246],[-420,196],[-432,120],[-412,44]];
const wrap=(i,n)=>((i%n)+n)%n,ss=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};
// cheap smooth noise in -0.5..0.5
const hs=(i,j)=>{let h=Math.imul(i,374761393)+Math.imul(j,668265263)|0;h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296-.5},hn=(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);const p=hs(i,j),q=hs(i+1,j),r=hs(i,j+1),s=hs(i+1,j+1);return p+(q-p)*a+(r-p)*b+(p-q-r+s)*a*b};
export function makeTrack(){
  const raw=[],n=P.length;for(let i=0;i<n;i++){const a=P[wrap(i-1,n)],b=P[i],c=P[wrap(i+1,n)],d=P[wrap(i+2,n)];for(let k=0;k<40;k++){const t=k/40,t2=t*t,t3=t2*t;raw.push([0,1].map(q=>.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t2+(3*b[q]-a[q]-3*c[q]+d[q])*t3)))}}
  let L=0;const cum=[0];for(let i=0;i<raw.length;i++){const a=raw[i],b=raw[wrap(i+1,raw.length)];L+=Math.hypot(b[0]-a[0],b[1]-a[1]);cum.push(L)}
  const N=Math.round(L/2),ds=L/N,x=new Float64Array(N),z=new Float64Array(N);for(let i=0,j=0;i<N;i++){const s=i*ds;while(cum[j+1]<s)j++;const t=(s-cum[j])/(cum[j+1]-cum[j]),a=raw[j],b=raw[wrap(j+1,raw.length)];x[i]=a[0]+(b[0]-a[0])*t;z[i]=a[1]+(b[1]-a[1])*t}
  for(let r=0;r<14;r++){const X=x.slice(),Z=z.slice();for(let i=0;i<N;i++){const a=wrap(i-1,N),b=wrap(i+1,N);x[i]=(X[a]+2*X[i]+X[b])/4;z[i]=(Z[a]+2*Z[i]+Z[b])/4}}
  const tx=new Float64Array(N),tz=new Float64Array(N),k=new Float64Array(N),y=new Float64Array(N),wl=new Float64Array(N),wr=new Float64Array(N),bl=new Float64Array(N),br=new Float64Array(N),lamp=new Float64Array(N);
  for(let i=0;i<N;i++){const a=wrap(i-1,N),b=wrap(i+1,N),h=Math.hypot(x[b]-x[a],z[b]-z[a]);tx[i]=(x[b]-x[a])/h;tz[i]=(z[b]-z[a])/h}
  for(let i=0;i<N;i++){const a=wrap(i-3,N),b=wrap(i+3,N);k[i]=Math.atan2(tx[a]*tz[b]-tz[a]*tx[b],tx[a]*tx[b]+tz[a]*tz[b])/(6*ds);
    const s=i*ds,u=2*Math.PI*s/L;y[i]=9*(1-Math.cos(u-.55))-9*(1-Math.cos(.55))+3.2*Math.sin(2*u+.4)-3.2*Math.sin(.4)+1.1*Math.sin(5*u);
    const pad=ss(250,275,s)*ss(362,337,s);wl[i]=4.5;wr[i]=4.5+19*pad;bl[i]=wl[i]+2.3;br[i]=wr[i]+2.3;lamp[i]=Math.max(ss(60,80,s)*ss(560,540,s),ss(850,870,s)*ss(1190,1170,s),ss(1560,1580,s)*ss(1850,1830,s),ss(L-160,L-140,s))}
  const T={N,ds,L,x,z,tx,tz,k,y,wl,wr,bl,br,lamp,rl:new Float32Array(N),rr:new Float32Array(N),
    at(s){const f=wrap(s/ds,N),i=f|0,j=(i+1)%N,t=f-i,m=(a)=>a[i]+(a[j]-a[i])*t;return{x:m(x),z:m(z),y:m(y),tx:m(tx),tz:m(tz),k:m(k),wl:m(wl),wr:m(wr),bl:m(bl),br:m(br),lamp:m(lamp),i}},
    // nearest centre-line point; hint keeps it cheap
    find(px,pz,hint=-1){let b=1e18,q=0;const go=i=>{const a=px-x[i],c=pz-z[i],d=a*a+c*c;if(d<b){b=d;q=i}};if(hint>=0)for(let i=-14;i<=14;i++)go(wrap(hint+i,N));if(hint<0||b>1600)for(let i=0;i<N;i++)go(i);const a=px-x[q],c=pz-z[q],al=a*tx[q]+c*tz[q];return{i:q,s:wrap(q*ds+al,L),lat:-a*tz[q]+c*tx[q]}},
    // unevenness of the real surface, metres: long waves, patches, coarse grain. Packed snow is rougher
    bump(px,pz,snow){return hn(px*.052,pz*.052)*.020+hn(px*.13+9,pz*.13)*.0135+hn(px*.40+21,pz*.40+3)*.0030+hn(px*1.05,pz*1.05+5)*(snow?.0060:.0022)+(snow?hn(px*3.1,pz*3.1)*.0022:0)-(hn(px*.33+40,pz*.33)>.40?.0045:0)},
    height(s){const f=wrap(s/ds,N),i=f|0;return y[i]+(y[(i+1)%N]-y[i])*(f-i)}};
  return T}
export{hn};
