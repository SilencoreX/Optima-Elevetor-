import sys; sys.path.insert(0,'/home/claude/web3d')
import bpy, math, lib, parts
from lib import *
MODE=sys.argv[1]   # glb | poster
RT=(MODE=='glb')
lib.fresh(1600,900,40,.1)
M=lib.mats(rt=RT)
M['wall']=mat('wall2',(.27,.23,.18),.5); M['paint']=mat('paint2',(.67,.63,.55),.45); M['stone']=mat('stone',(.37,.34,.28),.2)
bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[0].default_value=(.9,.86,.8,1)
Wd=9.0; WH=4.3
R=empty('hero')
P=[]
def stripboxes():
    out=[]
    # fluted wall panels
    for x0,x1 in ((-Wd/2,-.9),(.9,Wd/2)):
        n=int((x1-x0)/.2)
        for k in range(n):
            x=x0+.1+k*.2
            out.append(box((x,-.06,WH/2),(.14,.12,WH),M['wall'],.004,'flute'))
    return out
# wall base slab behind flutes
P.append(box((-Wd/4-.45,.05,WH/2),(Wd/2-.9,.1,WH),M['paint'],0,'wallL'))
P.append(box((Wd/4+.45,.05,WH/2),(Wd/2-.9,.1,WH),M['paint'],0,'wallR'))
P.append(box((0,.05,(2.4+WH)/2),(1.8,.1,WH-2.4),M['paint'],0,'wallT'))
P+=stripboxes()
P.append(box((0,-.06,(2.4+WH)/2+.05),(1.84,.12,WH-2.4),M['wall'],.004,'headwall'))
# brass inlays
for x in (-.93,.93): P.append(box((x,-.13,WH/2),(.02,.02,WH),M['brassS'],0,'inlay'))
for z in (2.78,): 
    for xs,xe in ((-Wd/2,-.93),(.93,Wd/2)): P.append(box(((xs+xe)/2,-.13,z),(xe-xs,.02,.025),M['brassS'],0,'inlayH'))
# door frame
jw=.11
for sx in (-1,1): P.append(box((sx*(.76+jw/2),-.1,1.2),(jw,.16,2.4),M['brass'],.006,'jamb'))
P.append(box((0,-.1,2.35),(1.52+2*jw,.16,.2),M['brass'],.006,'head'))
for sx in (-1,1): P.append(box((sx*(.76+jw+.012),-.17,1.2),(.012,.02,2.4),M['orangeE'],0,'glowstrip'))
P.append(box((0,-.17,2.46),(1.52+2*jw+.024,.02,.012),M['orangeE'],0,'glowstrip'))
# lantern
P.append(box((0,-.16,2.7),(.52,.05,.22),M['black'],.01,'lantern'))
P.append(text('12',(0,-.19,2.64),.15,M['digit'],.006,(math.pi/2,0,0)))
for sx in (-1,1): P.append(box((sx*.17,-.19,2.72),(.03,.006,.09),M['digit'],0,'arrow'))
# logo
P.append(text('OPTIMA',(0,-.16,3.42),.36,M['brassS'],.025,(math.pi/2,0,0),None,'CENTER',1.18))
P.append(text('ELEVATOR PRIVATE LIMITED',(0,-.14,3.08),.07,M['inox'],.008,(math.pi/2,0,0),None,'CENTER',1.7))
# call panel
P.append(box((1.45,-.12,1.05),(.12,.03,.34),M['black'],.008,'callplate'))
for z,c in ((1.12,M['orangeE']),(.97,M['warm'])):
    P.append(torus((1.45,-.14,z),.028,.005,M['brassS'],(math.pi/2,0,0))); P.append(cyl((1.45,-.137,z),.024,.008,c,(math.pi/2,0,0),32))
# sconces
for x in (-3.2,-2.0,2.0,3.2):
    P.append(box((x,-.12,2.0),(.07,.05,1.5),M['warm'],.01,'sconce'))
# floor + ceiling
P.append(box((0,-8,-.05),(Wd+6,16.2,.1),M['stone'],0,'floor'))
P.append(box((0,-8,WH+.05),(Wd+6,16.2,.1),M['paint'],0,'ceiling'))
for y in (-1.5,-3.5,-5.5,-7.5): P.append(box((0,y,WH-.02),(Wd,.08,.02),M['led'],0,'ledline'))
# bench
P.append(box((-2.8,-1.2,.22),(1.9,.5,.44),M['stone'],.02,'bench')); P.append(box((-2.8,-1.2,.46),(1.95,.54,.05),M['brassS'],.01,'benchtop'))
# landing doors
dw=.76
def door(name,x0,s):
    e=empty(name,(x0,-.03,1.2))
    d=box((x0,-.03,1.2),(dw,.04,2.4),M['inox'],.004,name+'_p')
    st=box((x0-s*dw/2+s*.018,-.055,1.2),(.012,.006,2.34),M['orange'],0,name+'_s')
    il=box((x0,-.052,1.2),(dw-.09,.004,2.2),M['steel'],0,name+'_i')
    o=join_([d,st,il],name+'_m'); 
    bpy.context.view_layer.update(); o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted(); return e
def join_(objs,name): return parts.join(objs,name)
DL=door('DoorL',-dw/2,-1); DR=door('DoorR',dw/2,1)
if not RT: DL.location.x-=.62; DR.location.x+=.62
# cabin behind
c=parts.cabin(M,'passenger',open_=(0.0 if RT else .62),rt=RT)
c['root'].location=(0,c['D']/2+.22,0)
c['root'].rotation_euler=(0,0,math.pi)
# rotate so doors face -Y (cabin built facing -Y already) -> keep, so no rotation
c['root'].rotation_euler=(0,0,0)
c['root'].name='cabin'; c['DL'].name='CabinDoorL'; c['DR'].name='CabinDoorR'
# shaft box (dark) around cabin
cy=c['D']/2+.22; sw=c['W']/2+.35; sd=c['D']/2+.3
P.append(box((-sw,cy,c['H']/2),(.1,c['D']+.6,c['H']+.4),M['black'],0,'shaftL')); P.append(box((sw,cy,c['H']/2),(.1,c['D']+.6,c['H']+.4),M['black'],0,'shaftR'))
P.append(box((0,cy+sd,c['H']/2),(c['W']+.8,.1,c['H']+.4),M['black'],0,'shaftB')); P.append(box((0,cy,c['H']+.25),(c['W']+.8,c['D']+.6,.1),M['black'],0,'shaftT'))
for p in P: pass
parent(P+[DL,DR,c['root']],R)
# lights for cycles
if not RT:
    area((0,-1.2,3.9),4.5,200,(1,.88,.7),(0,0.3,1.1),sy=3.0)
    area((-3.6,-2.0,2.2),1.0,90,(1,.75,.5),(-3.0,0,1.5),sy=2.0)
    area((3.6,-2.0,2.2),1.0,90,(1,.75,.5),(3.0,0,1.5),sy=2.0)
    area((0,c['D']/2+.4,2.1),1.0,120,(1,.82,.55),(0,-3,1.2),sy=1.0)
    camera((0.0,-7.6,1.75),(0,0,1.85),34,dof=7.6,fstop=5.6)
    lib.render('/home/claude/web3d/out/hero_poster.png','PNG')
else:
    bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT','CAMERA'): bpy.data.objects.remove(o)
    # curves (text) -> mesh handled by exporter apply
    bpy.ops.export_scene.gltf(filepath='/home/claude/web3d/out/hero.glb',export_format='GLB',export_apply=True,export_yup=True,export_cameras=False,export_lights=False,export_image_format='WEBP' if False else 'AUTO',export_texcoords=False,export_normals=True,export_draco_mesh_compression_enable=False)
