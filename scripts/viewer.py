import sys; sys.path.insert(0,sys.argv[1]); from pm import *; import scipy.ndimage as nd; from skimage.measure import marching_cubes
h=.5;pad=12; F=np.load('F.npz')['F'].astype(np.float32)/250; F[:,:,:pad]=F[:,:,pad:pad+1]; B=np.load('B.npz')['B']; S0=F>.5
G=np.where(B==S0,F,B.astype(np.float32)); a=nd.gaussian_filter(G,(.65,1.25,.65)); b=nd.gaussian_filter(G,(1.1,1.4,1.1)); w=nd.gaussian_filter(nd.binary_dilation(B!=S0,iterations=2).astype(np.float32),1.5); G=a*(1-w)+b*w
v,t,_,_=marching_cubes(np.pad(G,1),.5001,gradient_direction='ascent'); m=trimesh.Trimesh((v-1+.5-pad)*h,t,process=True)
if m.volume<0:m.invert()
M=mk(m).trim_by_plane([0,0,1],.05); M=max(M.decompose(),key=lambda q:q.volume()).translate([0,0,-.05]); print('full',M.num_tri(),flush=True)
for p in((141.25,123.25),(9.75,134.75),(116.75,26.25),(22.75,29.25)): M=M-mf.Manifold.cylinder(12,1.05,1.05,32).translate([*p,46])
M=M.simplify(.036); cap,base=M.split_by_plane([0,0,1],52.)
sol=(G>.5).astype(np.float32); occ=.6*nd.gaussian_filter(sol,3.)+.4*nd.gaussian_filter(sol,8.)   # share of nearby space that is bone: high in crevices
for n,q in(('cap',cap),('base',base)):
    s=tm(q); f=s.faces.copy(); V=s.vertices; N=s.face_normals; z=V[f][:,:,2]; cut=(abs(N[:,2])>.995)&(np.ptp(z,axis=1)<.03)&((abs(z.mean(1)-52)<.04)|(abs(z.mean(1))<.04))
    u,inv=np.unique(f[cut],return_inverse=True); f[cut]=inv.reshape(-1,3)+len(V); sh=nd.map_coordinates(occ,(V/h-.5+pad).T,order=1); sh=np.clip((sh-.42)/.38,0,1); sh=np.r_[sh,np.full(len(u),.1)]; V=np.vstack([V,V[u]])
    p=np.round((V-[74.35,94.25,75.])/.005).astype(np.int16); i=f.astype(np.uint32).reshape(-1); i3=np.stack([i&255,(i>>8)&255,i>>16],1).astype(np.uint8)
    # vertex count, triangle count, positions in 0.005 mm steps, one shade per vertex, 3-byte vertex numbers
    raw=np.array([len(V),len(f)],np.uint32).tobytes()+p.tobytes()+(255*(1-sh)).astype(np.uint8).tobytes()+i3.tobytes(); open(f'{sys.argv[2]}/{n}.bin','wb').write(raw); print(n,'tris',len(f),'verts',len(V),'body ok',s.is_watertight)
