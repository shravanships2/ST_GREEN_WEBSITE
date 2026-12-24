import sys, os
sys.path.insert(0,'/home/claude/work/render')
import shots as S, parts as P, bpy, json, time
from lib import *
w,h,spp,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
S.ASPECT=w/h; S.SUN=(235.0,46.0,0.05); P.BLOCK=(125.0,130.0,130.0)
_m=P.materials
def mats(*a,**k):
    M=_m(*a,**k)
    M['slabtop']=mat_concrete('slabtop2',(0.375,0.352,0.318),scale=6.0,contrast=0.12,bump=0.25); M['slabcut']=mat_concrete('slabcut2',(0.33,0.315,0.29),scale=40.0,contrast=0.14,bump=0.3,pebbles=0.75); M['grout']=mat_concrete('grout2',(0.66,0.655,0.635),scale=55.0,contrast=0.10,bump=0.35)
    return M
P.materials=mats
reset(); r=bpy.context.scene.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100
t0=time.time(); co,ann=S.shot_plant(False,1); render(out,w,h,spp); print('done hero',round(time.time()-t0,1),'s')
