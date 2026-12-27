import numpy as np,torch
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
z=np.load('fus.npz');A,C,aO,cO,ps=z['A'],z['C'],z['aO'],z['cO'],float(z['ps'])
dv='cpu'; x0,x1=85,425
xs=cO[0,0]+np.arange(x0,x1)*ps
us=np.arange(-140,92,ps); rows=np.arange(411,98,-1); ns=cO[0,2]-rows*ps
nx,nu,nn=len(xs),len(us),len(ns); print(nx,nu,nn)
def box(centres,grid,w):
    M=np.clip(np.minimum(grid+ps/2,centres[:,None]+w/2)-np.maximum(grid-ps/2,centres[:,None]-w/2),0,None)
    s=M.sum(1); ok=s>w*0.6; return M/np.maximum(s,1e-6)[:,None],ok
T=lambda a:torch.tensor(np.asarray(a),dtype=torch.float32,device=dv)
Wn,okn=box(aO[:,2]+0.35,ns,5.0); Wu,oku=box(cO[:,1],us,2.0)
print('ok',okn.sum(),oku.sum())
ct=T(np.moveaxis(C[:,rows][:,:,x0:x1],(0,1,2),(1,2,0)))/1000   # x,u,n
Wn,Wu=T(Wn),T(Wu)
# axial on model u grid: linear resample data in u per slice (rows)
ad=np.zeros((nx,nu,len(A)),np.float32); 
for i in range(len(A)):
    r=(us-aO[i,1])/ps; k=np.clip(np.floor(r).astype(int),0,510); f=np.clip(r-k,0,1)[:,None]
    im=A[i][k]*(1-f)+A[i][k+1]*f
    fx=(xs-aO[i,0])/ps; kx=np.floor(fx).astype(int); g=fx-kx
    ad[:,:,i]=(im[:,kx]*(1-g)+im[:,kx+1]*g).T
ad=T(ad)/1000; okn=T(okn);oku=T(oku)
j=np.clip((us-cO[0,1])/2,0,107.999); k=np.floor(j).astype(int); f=T(j-k)[None,:,None]
V=ct[:,k]*(1-f)+ct[:,k+1]*f
# blur in-u matches 2-pt interpolation of data (slight)
V.requires_grad_(True); opt=torch.optim.Adam([V],lr=.02)
def fwd(V): return V@Wn.T, torch.einsum('ku,xun->xkn',Wu,V)
N=110
for it in range(N):
    for g in opt.param_groups: g['lr']=.02*(1-it/N)+.001
    opt.zero_grad(); a,c=fwd(V)
    ra=((a-ad)**2*okn).sum(); rc=((c-ct)**2*oku[None,:,None]).sum()
    eps=.02
    tv=sum((torch.sqrt((V.diff(dim=d))**2+eps**2)-eps).sum() for d in(0,1,2))
    (ra+rc+.004*tv).backward(); opt.step()
    if it%10==0 or it==N-1: print(it,'rms HU ax %.1f cor %.1f'%(1000*(ra/(okn.sum()*nx*nu))**.5,1000*(rc/(oku.sum()*nx*nn))**.5),float(tv),flush=True)
v=(V.detach().cpu().numpy()*1000).astype(np.float32)
np.savez('vol.npz',v=v,xs=xs,us=us,ns=ns)
fig,ax=plt.subplots(2,3,figsize=(21,14)); m=nx//2-5
for r,(lo,hi) in enumerate([(-300,1500),(-20,90)]):
    ax[r,0].imshow(v[m].T[::-1],cmap='gray',vmin=lo,vmax=hi);ax[r,1].imshow(v[:,nu//2].T[::-1],cmap='gray',vmin=lo,vmax=hi);ax[r,2].imshow(v[:,:,60].T,cmap='gray',vmin=lo,vmax=hi)
plt.tight_layout();plt.savefig('fuse.png',dpi=60)
