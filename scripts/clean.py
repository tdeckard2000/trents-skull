import sys; sys.path.insert(0,sys.argv[1]); from pm import *; import scipy.ndimage as nd
from skimage.measure import marching_cubes
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
z=np.load('F.npz'); F=z['F'].astype(np.float32)/250; h=.5; pad=12
F[:,:,:pad]=F[:,:,pad:pad+1]                     # continue the scan cut downward so the base stays a true plane
S=F>.5; edt=nd.distance_transform_edt
def comp(a,minv,conn=1):
    L,_=nd.label(a,nd.generate_binary_structure(3,conn)); c=np.bincount(L.ravel()); k=c>minv; k[0]=False; return k[L]
V=lambda a:a[:,:,pad:].sum()*h**3/1000
def opn_(a,r): e=edt(a)*h>r; return edt(~e)*h<=r
S0=S.copy()
hu=np.load('hu.npz')['hu']; hu[:,:,:pad+1]=hu[:,:,pad+1:pad+2]
def reachable(solid,r):
    fr=edt(~solid)*h>r; L,_=nd.label(fr); b=np.unique(np.r_[L[2].ravel(),L[-3].ravel(),L[:,2].ravel(),L[:,-3].ravel(),L[:,:,-3].ravel()]); b=b[b>0]; return edt(~np.isin(L,b))*h<=r
air=hu<-250; ext=reachable(hu>-250,2.0)              # outside air incl. ear canals
x,y,k=np.ogrid[:S.shape[0],:S.shape[1],:S.shape[2]]; ax=abs(x-157)
sinus=air&~nd.binary_dilation(ext,iterations=2)
reg=((k>=42)&(k<82)&(ax<50)&(y>22)&(y<210))|((k>=48)&(k<115)&(y<80))|((k<125)&(ax>45)&(y>205))|((k<50)&(ax>=23)&(ax<70)&(y>82)&(y<182))|((k>=80)&(k<100)&(ax<50)&(y>120)&(y<215))
fill=nd.binary_dilation(sinus&reg,iterations=3)&~nd.binary_dilation(ext,iterations=2)&reg
print('sinus fill ml',V(fill&~S),flush=True)
nose=(k<43)&(ax<23)&(y>74)&(y<172)
cx=[]; ys=np.arange(60,188)
for yy in ys:
    q=np.where(S[150:165,yy,pad:43])[0]; cx.append(np.median(q)+150 if len(q)>4 else np.nan)
cx=np.array(cx); g_=~np.isnan(cx); cx=nd.gaussian_filter1d(np.interp(ys,ys[g_],cx[g_]),5); print('septum x',cx[::16].round(1))
sept=np.zeros_like(S)
for yy,c_ in zip(ys,cx): sept[:,yy,:44]=(abs(np.arange(S.shape[0])-c_)<=1.8)[:,None]
S=(S&~nose)|sept|fill
S=comp(S,int(3000/h**3))
# stray spur on the vault
top=k>130; S&=~(top&~opn_(S,1.5))
# 1 fill everything a >=RF-radius ball cannot reach from outside (air cells, sinuses, pinholes, slits)
RF=1.75; d=edt(~S)*h; free=d>RF; L,_=nd.label(free); out=L==L[0,0,-1]; reach=edt(~out)*h<=RF; A=S|~reach; mid=(ax<52)&(k>=42)&(k<82)&(y<215)|(ax>25)&(y>195)&(k>25)&(k<110)|(ax<75)&(k<46)&(y>85)&(y<185); A|=mid&~reachable(A,3.0)&~ext; print('filled ml',V(A)-V(S),flush=True)
# bottom-facing pockets: outside only counted from sides/top/bed openings wider than RF, handled above
# 2 thicken plates thinner than 1.6 mm (broad thin bone), drop thin spicules
core=nd.binary_erosion(A,iterations=1); di=edt(A)*h
def opn(a,r): e=edt(a)*h>r; return edt(~e)*h<=r
thick=opn(A,.75); thin=A&~thick; plates=comp(thin,int(20/h**3)); spic=thin&~plates; print('thin plates ml',V(plates),'spicules removed ml',V(spic),flush=True)
B=thick|plates; B|=(edt(~plates)*h<=.5)
B=comp(B,int(3000/h**3)); print('solid ml',V(B))
# refill after changes
d=edt(~B)*h; L,_=nd.label(d>1.25); out=L==L[0,0,-1]; B=B|~(edt(~out)*h<=1.25)
# 3 keep sub-voxel surface where unchanged, smooth
G=np.where((B==S0),F,B.astype(np.float32)); G=nd.gaussian_filter(G,(1.0,1.4,1.0))
f=np.pad(G,1); v,t,_,_=marching_cubes(f,.5001,gradient_direction='ascent'); v=(v-1+.5-pad)*h
m=trimesh.Trimesh(v,t,process=True)
if m.volume<0: m.invert()
M=mk(m).trim_by_plane([0,0,1],0.05); ps=sorted(tm(M).split(only_watertight=False),key=lambda q:-abs(q.volume)); print('parts',[round(p.volume) for p in ps[:6]])

q=ps[0]; dv=nd.map_coordinates(edt(~B)*h,(q.vertices/h-.5+pad).T,order=1); w=dv>.9; print('verts >0.9mm off solid',w.sum(), q.vertices[w][:3].round(1).tolist())
M=mk(ps[0]).simplify(.04).translate([0,0,-.05]); metrics(M,'CLEAN'); vmetric(S0,h,pad,'orig'); vmetric(B,h,pad,'clean'); m=tm(M); m.export('skull_print.ply'); np.savez_compressed('B.npz',B=B)
print('max off-surface mm',abs(nd.map_coordinates((edt(~B)-edt(B))*h,((m.vertices)/h-.5+pad).T,order=1)*(m.vertices[:,2]>1)).max())
Z=52.; kz=int(Z/h)+pad
w=np.min([edt(B[:,:,j]) for j in range(kz-14,kz+14)],axis=0)*h; ang=np.degrees(np.arctan2(np.arange(B.shape[1])[None,:]-200,np.arange(B.shape[0])[:,None]-157)); pins=[]
for c in(45,135,-45,-135):
    q=np.where(abs(ang-c)<30,w,0); i=np.unravel_index(q.argmax(),q.shape); pins.append(((i[0]-pad+.5)*h,(i[1]-pad+.5)*h)); print('pin',pins[-1],'clear radius',q.max())
P=M
for p in pins: P=P-mf.Manifold.cylinder(12,1.05,1.05,32).translate([p[0],p[1],Z-6])
cap,base=P.split_by_plane([0,0,1],Z); cap=cap.translate([0,0,-Z])
for q,nm in((cap,'cap'),(base,'base')):
    c=[a for a in q.decompose() if a.volume()>50]; print(nm,'bodies',len(c)); metrics(q,nm.upper()); tm(q).export(f'skull_{nm}.ply')
vmetric(B[:,:,kz-pad:],h,pad,'cap'); vmetric(B[:,:,:kz],h,pad,'base')
fig,ax=plt.subplots(2,6,figsize=(42,18))
for i,k in enumerate([14,24,40,60,75,95]): ax[0,i].imshow(S0[:,:,k].T,cmap='gray');ax[1,i].imshow(B[:,:,k].T,cmap='gray');ax[0,i].set_title('z=%.0fmm'%((k-pad)*h))
plt.tight_layout();plt.savefig('cl.png',dpi=40)
