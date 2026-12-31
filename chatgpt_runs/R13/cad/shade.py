"""Shape shading from original STEP triangulations, no photo textures."""
from base import *
from PIL import Image
for side,arr in [('front',surface()[0]),('back',surface()[1])]:
 h=-arr if side=='front' else arr
 bg=~np.isfinite(h)
 filled=h[tuple(ndi.distance_transform_edt(bg,return_distances=False,return_indices=True))]
 H=ndi.gaussian_filter(filled,2)
 a,b=np.gradient(H,.2);norm=np.sqrt(1+a*a+b*b)
 val=(.94-.28*a-.23*b)/norm
 ao=ndi.gaussian_filter(bg.astype(float),9)
 v=np.clip(.58+.43*val-.20*ao,.39,1.0)
 rgb=v[:,:,None]*np.array([234,229,217])
 rgb[:200]=v[:200,:,None]*np.array([162,180,194])
 rgb[bg]=255
 rgb=rgb[::-1,::-1,:] if side=='front' else rgb[::-1,:,:]
 Image.fromarray(rgb.astype('uint8')).save(ROOT/'cad'/(side+'_shade.png'))
