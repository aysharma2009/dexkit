function render(w,h,a,b,z,span,mode){
const pix=new Uint8ClampedArray(w*h*4),depth=new Float32Array(w*h).fill(-1e6),s=Math.min(w,h)/span,A=Math.cos(a),B=Math.sin(a),C=Math.cos(b),D=Math.sin(b)
for(let i=0;i<pix.length;i+=4)pix.set([244,247,249,255],i)
let offset=0
for(let [name,col,n] of meta){
let end=offset+n*9,r=parseInt(col.slice(0,2),16),g=parseInt(col.slice(2,4),16),bl=parseInt(col.slice(4),16)
if(mode===1&&['B0','B1'].includes(name)||mode===2&&!['Wrap','Deck','Yoke','Left','Right','LeftShoe','RightShoe','Collar'].includes(name)){offset=end;continue}
let p=new Float64Array(9)
for(;offset<end;offset+=9){
for(let j=0;j<9;j+=3){
 let x=data[offset+j],y=data[offset+j+1],u=data[offset+j+2]-z,v=x*B+y*A
 p[j]=w/2+s*(x*A-y*B);p[j+1]=h/2-s*(u*C+v*D);p[j+2]=s*(u*D-v*C)
}
let [x,y,d,X,Y,F,U,V,G]=p
let l=Math.max(0,Math.ceil(Math.min(x,X,U))),q=Math.min(w-1,Math.floor(Math.max(x,X,U))),t=Math.max(0,Math.ceil(Math.min(y,Y,V))),m=Math.min(h-1,Math.floor(Math.max(y,Y,V)))
if(q<l||m<t)continue
X-=x;Y-=y;U-=x;V-=y;F-=d;G-=d
let det=X*V-Y*U;if(Math.abs(det)<1e-7)continue
let nx=Y*G-F*V,ny=F*U-X*G
let shade=.52+.55*Math.max(0,(-.43*nx-.71*ny+.56*det)*Math.sign(det)/Math.hypot(nx,ny,det))
for(let j=t;j<=m;j++)for(let i=l;i<=q;i++){
 let e=((i-x)*V-(j-y)*U)/det,f=((j-y)*X-(i-x)*Y)/det
 if(e< -1e-6||f< -1e-6||e+f>1.000001)continue
 let k=j*w+i,H=d+e*F+f*G;if(H<=depth[k])continue
 depth[k]=H;k*=4;pix[k]=r*shade;pix[k+1]=g*shade;pix[k+2]=bl*shade
}
}}
for(let i=w;i<depth.length-w;i++)if(depth[i]>-1e5){
let fac=1
for(let j of [-1,1,w,-w])if(depth[i]-depth[i+j]>Math.max(3,s*1.8))fac*=.72
for(let k=4*i;k<4*i+3;k++)pix[k]*=fac
}
return pix
}
