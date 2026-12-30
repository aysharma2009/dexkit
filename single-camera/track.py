import cv2 as c,numpy as np,csv
c.setNumThreads(1)
def detect(im):
 g=c.cvtColor(im,c.COLOR_BGR2GRAY)
 # sustained dark wrist collar, bright palm above
 d=((g<96)&(im[:,:,0].astype('int16')+10>=im[:,:,2])).astype('float32')
 z=c.boxFilter(d,-1,(41,23))
 s=np.roll(z,-12,0)-np.roll(z,14,0)
 s+=.65*np.roll(c.blur((g>130).astype('float32'),(42,27)),20,0)
 s+=.45*np.roll(c.blur(d,(46,32)),-35,0)
 s[:290]=0;s[625:]=0
 s-=abs(np.arange(360)-179)*.002
 y,x=np.unravel_index(s.argmax(),s.shape)
 row=c.blur(d,(5,10))[y+13]>.55
 a=b=x
 while a>0 and row[a]:a-=1
 while b<359 and row[b]:b+=1
 if 36<b-a<150:x=(a+b)//2
 w=np.clip(b-a,65,125) if 36<b-a<150 else 85
 roi=g[:y-25]
 u=roi.astype('float32')
 std=c.blur(u*u,(7,7))-c.blur(u,(7,7))**2
 B,G,R=c.split(c.blur(im[:y-25],(7,7)))
 high=c.absdiff(roi,c.GaussianBlur(roi,(5,5),1))
 texture=c.blur(np.minimum(high,10).astype('float32'),(11,11))
 m=((texture>0)&((std>18)|((c.blur(roi,(5,5))<125)&(texture>1.0)&(B.astype("int16")>R.astype("int16")-10)))&(c.blur(roi,(5,5))<178)&(B.astype('int16')>R.astype('int16')-16)&((roi>29)&((c.blur(roi,(5,5))>60)|(B.astype("int16")>R.astype("int16")-6)))).astype('uint8')
 m[:max(0,y-int(5*w))]=0
 m[:, :max(0,x-int(1.82*w))]=0;m[:,x+int(1.94*w):]=0
 m[y-int(.42*w):]=0
 
 m=c.morphologyEx(m,c.MORPH_CLOSE,np.ones((5,5),np.uint8))
 m=c.morphologyEx(m,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(13,13)))
 cnt,_=c.findContours(m,c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)
 def keep(q):
  X,Y,W,H=c.boundingRect(q)
  if X+W>=359 and W>=9 and H>=28 and Y<y-100:return True
  if W>340 or H>285 or min(W,H)<13:return False
  if Y+H*.5>y-max(70,w*.82):return False
  if abs(X+W*.5-x)>max(w*1.42,105):return False
  mask=np.zeros((H,W),np.uint8)
  c.drawContours(mask,[q-np.array([X,Y],np.int32)],-1,255,-1)
  inner=c.erode(mask,np.ones((9,9),np.uint8),borderValue=0)
  noise=c.absdiff(roi[Y:Y+H,X:X+W],c.GaussianBlur(roi[Y:Y+H,X:X+W],(5,5),1))
  if W*H<450 and c.mean(noise,mask=inner)[0]<1.1:return False
  if c.mean(roi[Y:Y+H,X:X+W],mask=inner)[0]<51:return False
  if c.countNonZero(inner)<95 or c.countNonZero(inner)<.26*c.contourArea(q):return False
  if y-Y-H*.5>4.15*w:return False
  if (X+W*.5 < x-1.3*w and W<.55*w) or (X+W*.5<x-.85*w and Y+H*.5>y-1.21*w):return False
  if c.mean(noise,mask=inner)[0]<.92:return False
  return c.contourArea(q)>185 and (min(W,H)/max(W,H)>.24 or W>75)
 cnt=[q for q in cnt if keep(q)]
 if len(cnt)>5:cnt=sorted(cnt,key=c.contourArea,reverse=True)[:5]
 return int(x),int(y),int(w),cnt

def points(cnt,wscale=80):
 # Split fused covers along the longest spatial direction
 clusters=[]
 for q in cnt:
  X,Y,W,H=c.boundingRect(q)
  m=np.zeros((H,W),np.uint8)
  c.drawContours(m,[q-np.int32([X,Y])],-1,1,-1)
  clusters.append(np.column_stack(np.where(m)[::-1])[::3]+[X,Y])
 if not clusters:return []
 groups=np.ones(len(clusters),int)
 target=len(clusters) if max(p[:,0].max() for p in clusters)>=357 and len(clusters)<5 and min(p[:,0].min() for p in clusters)>135 else 5
 for _ in range(target-len(clusters)):
  scores=[]
  for p,k in zip(clusters,groups):
   width,height=np.ptp(p,axis=0)
   norm=np.linalg.eigvalsh(np.cov(p.T))
   val=(width**.55*len(p)**.36*norm[0]**.24)/(k+.55)**1.77
   if p[:,0].mean()==max(q[:,0].mean() for q in clusters) and p[:,1].mean()==max(q[:,1].mean() for q in clusters) and norm[1]>2.1*norm[0] and height<width*1.48:val*=.27
   if p[:,0].max()==max(q[:,0].max() for q in clusters) and p[:,1].max()==max(q[:,1].max() for q in clusters):
    if k>=2 and width<.53*(max(q[:,0].max() for q in clusters)-min(q[:,0].min() for q in clusters)):val*=.08
    if height<.54*(max(q[:,1].max() for q in clusters)-min(q[:,1].min() for q in clusters)) and len(clusters)>1:val*=.18
   if norm[1]>2.8*norm[0] and k==1 and len(clusters)>=3:val*=.54
   if k==1 and height<1.96*width and height>width*1.22 and width>.81*wscale and p[:,1].max()==max(q[:,1].max() for q in clusters) and p[:,0].max()==max(q[:,0].max() for q in clusters):val*=12
   if k==1 and norm[1]<3.9*norm[0] and width>.61*wscale and min(q[:,1].min() for q in clusters)==p[:,1].min():val*=1.7
   if k==1 and len(clusters)==2 and width>.71*wscale and p[:,1].max()==max(q[:,1].max() for q in clusters) and height>width:val*=10
   if k==1 and height>1.3*width and width>.54*wscale and p[:,1].min()==min(q[:,1].min() for q in clusters) and height>1.02*wscale and len(clusters)==3:val*=4
   if k==1 and width<.72*wscale and height<1.0*wscale and len(clusters)>3:val*=.2
   if k==1 and len(clusters)>=2 and p[:,0].min()>max(q[:,0].max() for q in clusters if q is not p)-.2*wscale and p[:,1].mean()>max(q[:,1].mean() for q in clusters if q is not p)+.43*wscale and height<1.4*wscale:val*=.1
   if k>=1 and len(clusters)==2 and p[:,0].min()>max(q[:,0].max() for q in clusters if q is not p) and height<1.43*width:val*=.002
   if k>=2 and len(clusters)==3 and width<1.1*wscale:val*=.25
   scores.append(val)
  groups[np.argmax(scores)]+=1
 out=[]
 for p,k in zip(clusters,groups):
  if k==1:parts=[p]
  else:
   centers=np.array([t.mean(0) for t in np.array_split(p[p[:,0].argsort()],k)])
   # seed a bent thumb separately below the index
   if p[:,0].max()==max(q[:,0].max() for q in clusters) and p[:,1].max()==max(q[:,1].max() for q in clusters) and np.ptp(p[:,1])>.77*np.ptp(p[:,0]):
    lower=p[:,1]>np.percentile(p[:,1],100-95/k)
    centers[-1]=p[lower].mean(0)
    centers[:-1]=[t.mean(0) for t in np.array_split(p[~lower][p[~lower,0].argsort()],k-1)]
   weight=1 if p[:,0].max()==max(q[:,0].max() for q in clusters) or np.ptp(p[:,1])>1.55*np.ptp(p[:,0]) else .95
   if k>=3 and p[:,0].max()!=max(q[:,0].max() for q in clusters):
    weight=.32
    if np.ptp(p[:,1])>np.ptp(p[:,0]) and np.corrcoef(p.T)[0,1]<-.35:
     centers=np.array([t.mean(0) for t in np.array_split(p[(p[:,0]-.95*p[:,1]).argsort()],k)])
     weight=1.2
   if k>=4 and p[:,1].max()==max(q[:,1].max() for q in clusters):
    # use low row of thumb when touching curled fingers
    lower=p[:,1]>np.percentile(p[:,1],100-133/k)
    centers[-1]=p[lower].mean(0)
    centers[:-1]=[t.mean(0) for t in np.array_split(p[~lower][p[~lower,0].argsort()],k-1)]
   for _ in range(7):
    diff=p[:,None,:]-centers
    dist=(diff**2*[1,weight]).sum(2)
    if weight==1.2:dist+=4*(diff[:,:,0]-diff[:,:,1])**2
    if k>=4 and p[:,1].max()==max(q[:,1].max() for q in clusters):
     dist[lower,-1]=0
     dist[~lower,-1]=1e9
     dist[~lower,:-1]=diff[~lower,:-1,0]**2+.27*diff[~lower,:-1,1]**2
    labels=dist.argmin(1)
    parts=[p[labels==i] for i in range(k)]
    if any(len(t)<5 for t in parts):
     parts=np.array_split(p[p[:,0].argsort()],k);break
    centers=np.array([t.mean(0) for t in parts])
  for t in parts:
   center=np.rint(t.mean(0)).astype(int)
   u=np.linalg.eigh(np.cov(t.T))[1][:,-1]
   if u[1]>0:u=-u
   a,b=np.percentile((t-center)@u,[8,92])
   out.append((center,np.rint(center+a*u).astype(int),np.rint(center+b*u).astype(int),k>1))
 return sorted(out,key=lambda p:p[0][0])
def render(im):
 x,y,w,cnt=detect(im)
 pts=points(cnt,w)
 simple=im.copy(); detail=im.copy()
 if not pts:return simple,detail,[],[x,y,w,None,None]
 palm=(int(.62*x+.38*np.mean([p[0][0] for p in pts])),int(y-.42*(y-min(p[0][1] for p in pts))))
 color=(247,227,20);amber=(40,175,255);ink=(44,29,13)
 def line(dst,a,b,col):
  c.line(dst,a,b,ink,5,c.LINE_AA);c.line(dst,a,b,col,2,c.LINE_AA)
 def dot(dst,a,col):
  c.circle(dst,a,6,ink,-1,c.LINE_AA);c.circle(dst,a,4,col,-1,c.LINE_AA)
 wrist=(x,y)
 yy=min(y+int(w*1.35),631)
 xx=np.where(im[yy-6:yy+1,:,1].mean(0)<85)[0]
 xx=xx[abs(xx-x)<.65*w]
 stem=(int(np.median(xx)) if len(xx)>10 else x,yy)
 for dst in (simple,detail):
  line(dst,stem,wrist,color);line(dst,wrist,palm,color);dot(dst,wrist,color)
 c.drawContours(detail,cnt,-1,ink,4,c.LINE_AA)
 c.drawContours(detail,cnt,-1,(162,255,87),2,c.LINE_AA)
 for center,a,b,fused in pts:
  col=amber if fused else color
  line(simple,palm,center,col);dot(simple,center,col)
  if not fused:line(detail,a,b,col)
  dot(detail,center,col)
 for dst in (simple,detail):dot(dst,palm,color)
 return simple,detail,pts,[x,y,w,*palm]

import argparse
from datetime import datetime
from pathlib import Path

def analyze(frame, mirror=False):
    if mirror:
        frame = c.flip(frame, 1)
    h,w = frame.shape[:2]
    # Keep proportions and show the actual analysis crop.
    pw,ph = min(w,round(h*9/16)), min(h,round(w*16/9))
    x,y = (w-pw)//2,(h-ph)//2
    im = c.resize(frame[y:y+ph,x:x+pw], (360,640), interpolation=c.INTER_AREA)
    simple, detail, pts, meta = render(im)
    panel = np.hstack([im,simple,detail])
    for i,title in enumerate(['Camera','Skeleton','Cover geometry']):
        c.rectangle(panel,(360*i,0),(360*i+359,30),(35,25,16),-1)
        c.putText(panel,title,(360*i+12,22),0,.57,(250,250,250),1,c.LINE_AA)
    return panel, pts, meta

def save(result):
    panel,pts,meta=result
    folder=Path('captures')
    folder.mkdir(exist_ok=True)
    path=folder/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    if not c.imwrite(str(path)+'.jpg',panel):
        raise OSError('Cannot save preview')
    with open(str(path)+'.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['point','x','y','merged','angle_deg_mod180'])
        out.writerow(['wrist',*meta[:2],'',''])
        out.writerow(['palm',*meta[3:],'',''])
        for i,(p,a,b,merged) in enumerate(pts,1):
            angle='' if merged else round(np.degrees(np.arctan2(*(b-a)[::-1]))%180,1)
            out.writerow([i,*p,int(merged),angle])
    print('Saved',path)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--camera',type=int,default=0)
    parser.add_argument('--image')
    parser.add_argument('--mirror',action='store_true')
    args=parser.parse_args()
    if args.image:
        frame=c.imread(args.image)
        if frame is None:
            parser.error('Cannot open image')
        save(analyze(frame,args.mirror))
        return
    cam=c.VideoCapture(args.camera)
    title='DexKit | S save | M mirror | Q quit'
    try:
        if not cam.isOpened():
            parser.error('Camera unavailable. Check permissions or try --camera 1')
        c.namedWindow(title,c.WINDOW_NORMAL)
        c.resizeWindow(title,1080,640)
        while True:
            ok,frame=cam.read()
            if not ok:
                parser.error('Camera stopped. Close other camera apps and retry.')
            result=analyze(frame,args.mirror)
            c.imshow(title,result[0])
            key=c.waitKey(10)&255
            if key in (27,81,113) or c.getWindowProperty(title,c.WND_PROP_VISIBLE)<1:
                break
            if key in (83,115):
                save(result)
            if key in (77,109):
                args.mirror=not args.mirror
    finally:
        cam.release()
        c.destroyAllWindows()

if __name__=='__main__':
    main()
