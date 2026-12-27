import sys,glob,pydicom,numpy as np
from scipy.ndimage import map_coordinates,uniform_filter1d
ax=[];co=[]
for f in glob.glob(sys.argv[1]+'/DICOM/*.dcm'):
    d=pydicom.dcmread(f)
    if int(d.SeriesNumber)==2: ax.append(d)
    if int(d.SeriesNumber)==300 and int(d.InstanceNumber)>1: co.append(d)
U=np.array(ax[0].ImageOrientationPatient[3:],float); X=np.array([1.,0,0]); N=np.cross(X,U)
ip=lambda d:np.array(d.ImagePositionPatient,float)
ax.sort(key=lambda d:ip(d)@N); co.sort(key=lambda d:ip(d)@U)
hu=lambda L:np.stack([d.pixel_array.astype(np.float32)+float(d.RescaleIntercept) for d in L])
A=np.maximum(hu(ax),-1024);C=np.maximum(hu(co),-1024)
ps=float(ax[0].PixelSpacing[0])
aO=np.array([[ip(d)@X,ip(d)@U,ip(d)@N] for d in ax]); cO=np.array([[ip(d)@X,ip(d)@U,ip(d)@N] for d in co])
print('U',U,'N',N,'ps',ps); print('ax org',aO[0],aO[-1],np.diff(aO,axis=0).mean(0)); print('co org',cO[0],cO[-1],np.diff(cO,axis=0).mean(0),np.ptp(cO,axis=0))
np.savez('fus.npz',A=A,C=C,aO=aO,cO=cO,U=U,N=N,ps=ps); np.savez('axes.npz',U=U,N=N)
# valid coronal rows (n extent)
val=(C>-1000).any(axis=(0,2)); r=np.where(val)[0]; print('cor rows',r[0],r[-1],'n range',cO[0,2]-r[0]*ps,cO[0,2]-r[-1]*ps)
# simulate axial slice from coronal at each coronal-u sample : average over 5mm in n
import itertools
for lab,w in(('u point',1),('u 2mm avg',4)):
  Af=uniform_filter1d(A,w,axis=1) if w>1 else A
  for thick in(1,5):
    best=[]
    for dn,du,dx in [(0,0,0),(-2.5,0,0),(2.5,0,0),(-1,0,0),(-.5,0,0),(.5,0,0),(1,0,0),(0,-1,0),(0,-.5,0),(0,.5,0),(0,1,0),(0,0,-.25),(0,0,.25),(0,0,.5)]:
        e=[]
        for i in range(6,27,4):
            u=cO[:,1]; x=np.arange(120,400)
            a=map_coordinates(Af[i],[(((u+du)-aO[i,1])/ps)[:,None].repeat(280,1),np.broadcast_to((cO[0,0]+x*ps+dx-aO[i,0])/ps,(len(u),280))],order=1,cval=-1024)
            offs=np.linspace(-2.25,2.25,10) if thick==5 else [0]
            s=0
            for o in offs:
                rr=(cO[0,2]-(aO[i,2]+dn+o))/ps; k=int(np.floor(rr)); f=rr-k
                s=s+C[:,k,120:400]*(1-f)+C[:,k+1,120:400]*f
            s/=len(offs); e.append(((s-a)**2).mean())
        best.append((round(float(np.sqrt(np.mean(e))),1),(dn,du,dx)))
    print(lab,'thick',thick,best[0],sorted(best)[:4])
