import numpy as np,trimesh,manifold3d as mf
def mk(m): 
    M=mf.Manifold(mf.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32))); assert M.status()==mf.Error.NoError; return M
def tm(M):
    o=M.to_mesh(); return trimesh.Trimesh(np.asarray(o.vert_properties)[:,:3].astype(float),np.asarray(o.tri_verts),process=False)
def area(p): return .5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
def metrics(M,name,step=2.0):
    zs=np.arange(.3,M.bounding_box()[5],step); isl=[];per=0;tiny=0;holes=0
    for z in zs:
        P=M.slice(float(z)).to_polygons(); a=np.array([area(p) for p in P]); isl.append((a>0).sum()); holes+=(a<0).sum(); tiny+=((a>0)&(a<4)).sum(); per+=sum(np.linalg.norm(np.roll(p,-1,0)-p,axis=1).sum() for p in P)
    m=tm(M); n=m.face_normals; c=m.triangles_center; ov=(n[:,2]<-np.cos(np.radians(45)))&(c[:,2]>.5)
    print(name,'faces',len(m.faces),'size',m.extents.round(1),'ml',round(m.volume/1000,1),'| islands/layer mean %.1f max %d'%(np.mean(isl),max(isl)),'tiny islands',tiny,'holes',holes,'outline m/layer %.2f'%(per/len(zs)/1000),'overhang cm2 %.0f'%(m.area_faces[ov].sum()/100),flush=True)
def toframe(m):
    z=np.load('axes.npz'); R=np.stack([[1.,0,0],z['U'],z['N']]); v=m.vertices@R.T; lo=v.min(0); return trimesh.Trimesh(v-lo,m.faces,process=False),R,lo
def vmetric(B,h,pad,name):
    import scipy.ndimage as nd
    B=B[:,:,pad:]; st=np.ones((3,3)); starts=0; need=np.zeros(B.shape[:2],bool); sup=0
    for k in range(B.shape[2]-2,-1,-1):
        above=B[:,:,k+1]; here=B[:,:,k]; need|=above&~nd.binary_dilation(here,st)&~here; need&=~here; sup+=need.sum()
    for k in range(1,B.shape[2]):
        L,n=nd.label(B[:,:,k],st)
        if n: t=nd.maximum(nd.binary_dilation(B[:,:,k-1],st),L,np.arange(1,n+1)); starts+=int((np.array(t)==0).sum())
    print(name,'mid-air starts',starts,'support-column volume ml %.0f'%(sup*h**3/1000),flush=True)
