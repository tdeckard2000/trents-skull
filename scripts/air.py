import sys,glob,pydicom,numpy as np; from scipy.ndimage import map_coordinates
z=np.load('F.npz'); lo=z['lo'];R=z['R'];sh=z['F'].shape;h=.5;pad=12; co=[]
for f in glob.glob(sys.argv[1]+'/DICOM/*.dcm'):
    d=pydicom.dcmread(f)
    if int(d.SeriesNumber)==300 and int(d.InstanceNumber)>1: co.append(d)
O=lambda d:R@np.array(d.ImagePositionPatient,float); co.sort(key=lambda d:O(d)[1]); C=np.stack([d.pixel_array-1024. for d in co]).astype(np.float32); C[C<-1024]=-1024
o=O(co[0]); ps=.507812; g=[lo[a]+(np.arange(sh[a])-pad+.5)*h for a in range(3)]
out=np.zeros(sh,np.int16)
for i in range(sh[0]):
    U,N=np.meshgrid(g[1],g[2],indexing='ij'); out[i]=map_coordinates(C,[(U-o[1])/2,(o[2]-N)/ps,np.full(U.shape,(g[0][i]-o[0])/ps)],order=1,mode='nearest')
np.savez_compressed('hu.npz',hu=out)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,5,figsize=(40,21))
for a,k in zip(ax.flat,[14,22,30,38,46,54,64,76,90,105]): a.imshow(out[:,:,k].T,cmap='gray',vmin=-1000,vmax=700);a.contour((z['F'][:,:,k]>125).T,[.5],colors='r',linewidths=.6);a.set_title('k%d z%.0f'%(k,(k-pad)*h),fontsize=20)
plt.tight_layout();plt.savefig('air.png',dpi=40)
