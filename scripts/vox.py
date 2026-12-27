import sys; sys.path.insert(0,sys.argv[1]); from pm import *; from PIL import Image,ImageDraw,ImageChops
m,R,lo=toframe(trimesh.load('skull.ply',process=False)); M=mk(m); metrics(M,'ORIGINAL')
h=.5; pad=12; S=4; e=m.extents; n=[int(np.ceil(x/h))+2*pad for x in e]; F=np.zeros(n,np.uint8)
for k in range(pad,n[2]-pad):
    z=(k-pad+.5)*h
    if z>=e[2]: continue
    acc=np.zeros((n[1]*S,n[0]*S),bool)
    for p in M.slice(z).to_polygons():
        q=(p/h+pad)*S; x0,y0=np.floor(q.min(0)).astype(int); x1,y1=np.ceil(q.max(0)).astype(int)+1
        im=Image.new('1',(int(x1-x0),int(y1-y0))); ImageDraw.Draw(im).polygon([tuple(a) for a in (q-[x0,y0]-.5)],fill=1,outline=0); acc[y0:y1,x0:x1]^=np.array(im)
    F[:,:,k]=(acc.reshape(n[1],S,n[0],S).mean((1,3)).T*250).astype(np.uint8)
print(F.shape,'vox ml',F.sum()/250*h**3/1000,m.volume/1000); np.savez_compressed('F.npz',F=F,lo=lo,R=R)
