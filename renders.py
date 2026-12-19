import sys, os, math; sys.path.insert(0,'/home/claude/web3d')
import bpy, lib, parts
from lib import *
job=sys.argv[1]; OUT='/home/claude/web3d/out/'
os.makedirs(OUT+job,exist_ok=True)
def skip(p): return os.path.exists(p)
def sky(top=(.03,.05,.1),hor=(.5,.28,.15)):
    w=lib.S.world; nt=w.node_tree; bg=nt.nodes['Background']
    tc=nt.nodes.new('ShaderNodeTexCoord'); g=nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type='LINEAR'
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,-math.pi/2,0)
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*hor,1); r.color_ramp.elements[1].color=(*top,1)
    r.color_ramp.elements[0].position=.45; r.color_ramp.elements[1].position=.62
    nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=1.2
if job.startswith('turn_'):
    kind=job[5:]; N=16
    lib.fresh(600,680,16,.15); M=lib.mats()
    root=getattr(parts,kind)(M); lib.studio()
    cams={'passenger':((3.3,-6.4,1.7),(0,0,1.3),50),'hospital':((3.6,-7.4,1.8),(0,.2,1.3),50),'goods':((5.6,-8.0,2.6),(0,0,1.45),50),'hydraulic':((7.4,-10.2,3.4),(.5,0,2.2),46)}[kind]
    camera(*cams)
    for i in range(N):
        p=OUT+f'{job}/{i:02d}.png'
        if skip(p): continue
        root.rotation_euler[2]=math.radians(-15+360*i/N); lib.render(p)
elif job=='seq':
    N=24
    lib.fresh(1024,576,14,.2); M=lib.mats()
    root=parts.machine(M,ropes_down=2.2); lib.studio(tint=(1,.5,.15))
    sheave=[o for o in bpy.data.objects if o.name.startswith('sheave')][0]
    cam=camera((0,-6,2),(0,0,1),42)
    for i in range(N):
        p=OUT+f'{job}/{i:02d}.png'
        if skip(p): continue
        k=i/(N-1); az=math.radians(-62+112*k); d=7.2-2.7*(math.sin(k*math.pi/2)); h=1.4+1.2*math.sin(k*math.pi)
        cam.location=(d*math.sin(az),-d*math.cos(az),h); aim(cam,(0,-.1,1.0+.1*k)); 
        sheave.rotation_euler[1]=math.radians(-i*7); lib.render(p)
elif job=='stills':
    specs=['about','cop','dda','svc1','svc2','svc3']
    for nm in specs:
        p=OUT+f'stills/{nm}.png'
        if skip(p): continue
        if nm=='about':
            lib.fresh(1000,1250,48,.2); M=lib.mats(); parts.machine(M); lib.studio(tint=(1,.5,.15)); camera((3.2,-4.3,2.1),(0,0,1.05),50,dof=5.5,fstop=3.5)
        elif nm=='cop':
            lib.fresh(800,1000,48,.2); M=lib.mats(); parts.cop_panel(M,(0,0,1.0)); lib.studio(); camera((.7,-1.1,1.15),(0,0,1.0),62)
        elif nm=='dda':
            lib.fresh(1200,900,40,.3); M=lib.mats(); parts.tower(M); lib.studio(False,.4,.2); sky(); camera((9,-24,3.8),(1.5,0,7.2),36)
            bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,0)); f=bpy.context.object; f.data.materials.append(mat('g',(.03,.035,.04),.3,.2))
        elif nm=='svc1':
            lib.fresh(800,560,44,.2); M=lib.mats(); parts.machine(M); lib.studio(tint=(1,.5,.15)); camera((1.7,-1.8,1.5),(.55,.7,.95),55,dof=2.8,fstop=2.8)
        elif nm=='svc2':
            lib.fresh(800,560,44,.2); M=lib.mats(); parts.machine(M); lib.studio(); camera((-1.0,-1.6,1.9),(-.6,-.4,1.2),50,dof=1.9,fstop=2.4)
        elif nm=='svc3':
            lib.fresh(800,560,44,.2); M=lib.mats(); parts.cop_panel(M,(0,0,1.0)); lib.studio(tint=(1,.5,.15)); camera((.55,-.7,1.3),(0,0,1.18),58,dof=.9,fstop=2.0)
        lib.render(p)
