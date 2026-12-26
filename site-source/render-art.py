"""Original Rendset still life, entirely procedural. Run in Blender background."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector

out=Path(sys.argv[sys.argv.index("--")+1])
def material(name, c, rough=.35, metallic=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*c,1)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metallic
    return m

def texture(m, scale, distance):
    nt=m.node_tree
    noise=nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=scale
    noise.inputs["Detail"].default_value=3.0
    bump=nt.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value=distance
    bump.inputs["Strength"].default_value=.28
    nt.links.new(noise.outputs["Fac"],bump.inputs["Height"])
    nt.links.new(bump.outputs[0],nt.nodes.get("Principled BSDF").inputs["Normal"])

def box(name, loc, size, angle, mat, radius):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    ob=bpy.context.object
    ob.name=name
    ob.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    ob.rotation_euler.z=angle
    ob.data.materials.append(mat)
    bev=ob.modifiers.new("Routed edge","BEVEL")
    bev.width=radius;bev.segments=4
    ob.modifiers.new("Weighted surface normals","WEIGHTED_NORMAL")
    return ob

def coil(mat, center, start, end, theta, scale):
    verts=[]; faces=[]
    n,k=128,12
    for i in range(n+1):
        u=i/n; a=start+(end-start)*u
        rad=scale*(1.08+.15*u)
        for j in range(k):
            b=j/k*2*math.pi
            width=.125*scale; height=.060*scale
            p=(rad+width*math.cos(b))
            x,y=p*math.cos(a),p*math.sin(a)
            z=scale*(.08+.73*u+.09*math.sin(a*1.5))+height*math.sin(b)
            verts.append((center[0]+x*math.cos(theta)-y*math.sin(theta),
                          center[1]+x*math.sin(theta)+y*math.cos(theta),center[2]+z))
    for i in range(n):
        for j in range(k):
            v=i*k+j; nxt=i*k+(j+1)%k
            faces.append((v,nxt,nxt+k,v+k))
    faces.extend([tuple(reversed(range(k))),tuple(range(n*k,(n+1)*k))])
    mesh=bpy.data.meshes.new("Cut aluminum spiral")
    mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(mat.name,mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True

def light(name,loc,target,energy,size,color):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=energy;data.shape="DISK";data.size=size;data.color=color
    o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def render(key, camera, target, ortho, dimensions, palette):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES";scene.cycles.samples=16;scene.cycles.use_denoising=True
    scene.render.threads_mode="FIXED";scene.render.threads=2
    scene.render.resolution_x,scene.render.resolution_y=dimensions
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.view_settings.view_transform="AgX"
    world=bpy.data.worlds.new("Studio surround");world.use_nodes=True
    world.node_tree.nodes["Background"].inputs[0].default_value=(.25,.29,.36,1)
    world.node_tree.nodes["Background"].inputs[1].default_value=.32
    scene.world=world
    paper=material("Paper",palette[0],.72);texture(paper,85,.016)
    card=material("Slate ceramic",palette[1],.39,.15);texture(card,130,.013)
    ring=material("Anodized mineral",palette[2],.25,.4);texture(ring,85,.008)
    pale=material("Machined alloy",palette[3],.31,.76)
    tag=material("Signal ceramic",palette[4],.43,.10)
    box("Cyclorama",(0,0,-.09),(200,200,.12),0,paper,.02)
    box("Proof block",(-.22,0,.19),(3.5,2.68,.41),-.20,card,.11)
    box("Cut mat",(.17,.13,.43),(3.17,2.15,.10),.105,paper,.04)
    coil(ring,(-.29,.07,.48),-.98,3.8,.80,.9)
    coil(pale,(-.29,.07,.48),1.24,6.26,.80,.69)
    coil(tag,(-.29,.07,.48),-1.51,1.86,1.20,.63)
    for i in range(9):
        box("Registration tick",(1.15+i*.095,-1.02,.038),(.015,.115 if i%4 else .23,.022),0,pale,.005)
    box("Swatch",(1.74,-.76,.10),(.7,.57,.17),.24,tag,.06)
    light("Softbox",(-3.1,-3.9,6.6),(0,0,0),900,4.1,(1.0,.90,.78))
    light("Cool bounce",(4,3.3,4),(0,0,.6),660,3.1,(.69,.83,1))
    light("Strip",(-2.8,4.0,2.5),(0,0,.7),170,2,(1,.68,.46))
    bpy.ops.object.camera_add(location=camera)
    cam=bpy.context.object;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type="ORTHO";cam.data.ortho_scale=ortho;scene.camera=cam
    scene.render.filepath=str(out/(key+".png"));bpy.ops.render.render(write_still=True)
warm=[(.22,.17,.125),(.075,.125,.121),(.16,.47,.39),(.71,.70,.65),(.61,.24,.13)]
render("orbit-master",(4.5,-7.3,6.4),(.1,0,.22),5.0,(1120,840),warm)
render("grain-detail",(3.4,-4.6,3.0),(.13,-.02,.64),2.65,(880,650),warm)
