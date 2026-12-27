import numpy as np, trimesh, fast_simplification as fs
from skimage.measure import marching_cubes
from trimesh.smoothing import filter_taubin
def mesh(field,level,z,target,iters):
    U,N=(np.load('axes.npz')[k] for k in('U','N')); ps=.507812
    f=np.pad(field,1,constant_values=level-500 if level>100 else 0)
    V,F,_,_=marching_cubes(f,level,gradient_direction='ascent')
    V=(V-1)*ps+np.array([z['xs'][0],z['us'][0],z['ns'][0]])
    P=np.c_[V[:,0],V[:,1:2]*U[1]+V[:,2:]*N[1],V[:,1:2]*U[2]+V[:,2:]*N[2]]
    m=trimesh.Trimesh(P,F,process=True); print('raw',len(m.faces),'vol',m.volume/1000,'wt',m.is_watertight,flush=True)
    filter_taubin(m,lamb=.5,nu=.53,iterations=iters)
    if m.volume<0: m.invert()
    import manifold3d as mf
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    mk=lambda v,f: mf.Manifold(mf.Mesh(v.astype(np.float32),f.astype(np.uint32)))
    M=mk(m.vertices,m.faces); assert M.status()==mf.Error.NoError, M.status()
    o=M.to_mesh(); v=np.asarray(o.vert_properties)[:,:3].astype(float); f=np.asarray(o.tri_verts)
    e=np.r_[f[:,:2],f[:,1:]]; nc,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False)
    t=v[f]; vol=np.bincount(l[f[:,0]],np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2]))/6,minlength=nc)
    k=abs(vol)>30; print('shells',nc,'kept ml',[round(float(x)/1000,2) for x in vol[k]]); f=f[k[l[f[:,0]]]]
    M=mk(v,f); assert M.status()==mf.Error.NoError, M.status()
    M=M.simplify(.03); o=M.to_mesh(); m=trimesh.Trimesh(np.asarray(o.vert_properties)[:,:3],np.asarray(o.tri_verts),process=False)
    print('final',len(m.faces),'vol',m.volume/1000,'wt',m.is_watertight,'extent',m.extents,flush=True); return m
