import sys; sys.path.insert(0,sys.argv[1]); from common import *
import scipy.ndimage as nd
from skimage.segmentation import watershed
z=np.load('vol.npz'); v=z['v'].copy(); T=300
B=v>T; L,n=nd.label(B); c=np.bincount(L.ravel());c[0]=0; S=L==c.argmax()
# C1/dens split in bottom block
k=45; b=v[:,:,:k]; H,n=nd.label((b>800)&S[:,:,:k]); ob=nd.find_objects(H); cs=np.bincount(H.ravel()); mk=np.zeros(b.shape,np.int32)
for i in range(1,n+1):
    if cs[i]<300: continue
    s=ob[i-1]; r=[(q.start,q.stop) for q in s]
    c1=r[0][0]>=110 and r[0][1]<=262 and r[1][0]>=258 and r[1][1]<=362 and r[2][1]<=30
    mk[H==i]=2 if c1 else 1; print('marker','C1' if c1 else 'skull',cs[i],r)
mk[(H==0)&S[:,:,:k]&(np.arange(k)>=38)&(b>500)]=1
W=watershed(-b,mk,mask=S[:,:,:k]); C1=np.zeros_like(S); C1[:,:,:k]=W==2; print('C1 ml',C1.sum()*.5078**3/1000)
S&=~C1; L,n=nd.label(S); c=np.bincount(L.ravel());c[0]=0; keep=c>1000; print('kept ml',np.sort(c[keep])[::-1]*.5078**3/1000); S=keep[L]
near=nd.binary_dilation(S,iterations=1)
f=np.where(S,v,np.where(near&~B&~C1,v,-200)); f[C1]=-200; f=np.minimum(f,1200)
np.save('skullmask.npy',S)
f=nd.gaussian_filter(f.astype(np.float32),(.35,.9,.5))
f[C1]=-200
m=mesh(f,T+.0137,z,1500000,20); m.export('skull.ply')
