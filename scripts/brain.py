import sys; sys.path.insert(0,sys.argv[1]); from pm import *; import scipy.ndimage as nd; from PIL import Image,ImageDraw
# turn the brain the same way as the skull models, so it sits in place inside them
R=np.array([[1.,0,0],[0,.953717,-.300706],[0,.300706,.953717]]); lo=np.array([-66.76316,-117.33986,-28.99666]); c=np.array([74.35,94.25,75.])
b=trimesh.load(sys.argv[2]); M=mk(trimesh.Trimesh(b.vertices@R.T-lo-[0,0,.05],b.faces,process=False)); print('full',M.num_tri(),flush=True)
h=.5;pad=20; bb=np.array(M.bounding_box()).reshape(2,3); o=bb[0]-pad*h; n=np.ceil((bb[1]-bb[0])/h).astype(int)+2*pad; sol=np.zeros(n,np.float32)
for k in range(n[2]):
    im=np.zeros((n[1],n[0]),bool)
    for p in M.slice(float(o[2]+(k+.5)*h)).to_polygons():
        i=Image.new('1',(int(n[0]),int(n[1]))); ImageDraw.Draw(i).polygon([tuple(a) for a in (p-o[:2])/h-.5],fill=1); im^=np.array(i)
    sol[:,:,k]=im.T
occ=.6*nd.gaussian_filter(sol,3.)+.4*nd.gaussian_filter(sol,8.)   # share of nearby space that is brain: high in the grooves
s=tm(M.simplify(.09)); V=s.vertices; f=s.faces
sh=np.clip((nd.map_coordinates(occ,((V-o)/h-.5).T,order=1)-.42)/.38,0,1)
p=np.round((V-c)/.005).astype(np.int16); i=f.astype(np.uint32).reshape(-1); i3=np.stack([i&255,(i>>8)&255,i>>16],1).astype(np.uint8)
raw=np.array([len(V),len(f)],np.uint32).tobytes()+p.tobytes()+(255*(1-sh)).astype(np.uint8).tobytes()+i3.tobytes(); open(f'{sys.argv[3]}/brain.bin','wb').write(raw)
print('tris',len(f),'verts',len(V),'MB',len(raw)/1e6,'body ok',s.is_watertight,'shade pct',np.percentile(sh,[5,50,95]).round(2))
