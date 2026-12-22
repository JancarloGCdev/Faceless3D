import bpy, bmesh, math, random, time
from mathutils import Vector, Matrix, Quaternion, noise
ROOT=__import__("os").path.dirname(__import__("os").path.abspath(__file__)).replace("\\","/")+"/"; TEX=ROOT+"tex/"; WORK=ROOT+"work/"
V=Vector
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o,col=None): (col or bpy.context.scene.collection).objects.link(o); return o
_M={}
def mat(n,col=(.5,.5,.5),r=.5,m=0,bump=0,bs=60,var=0,vs=4,emit=0,ecol=None,img=None,alpha=1,spec=.5,coat=0,rimg=None,trans=0):
    if n in _M: return _M[n]
    M=bpy.data.materials.new(n); M.use_nodes=True; nt=M.node_tree; N=nt.nodes; L=nt.links
    b=N["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m
    b.inputs["Specular IOR Level"].default_value=spec; b.inputs["Coat Weight"].default_value=coat; b.inputs["Transmission Weight"].default_value=trans
    tc=N.new("ShaderNodeTexCoord")
    if var:
        nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=vs; nz.inputs["Detail"].default_value=8; nz.inputs["Roughness"].default_value=.65
        L.new(tc.outputs["Object"],nz.inputs["Vector"]); mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"
        mx.inputs[6].default_value=(*[c*(1-var) for c in col],1); mx.inputs[7].default_value=(*[min(1,c*(1+var*.6)) for c in col],1)
        L.new(nz.outputs["Fac"],mx.inputs[0]); L.new(mx.outputs[2],b.inputs["Base Color"])
        mr=N.new("ShaderNodeMapRange"); mr.inputs[3].default_value=max(.05,r-.18); mr.inputs[4].default_value=min(1,r+.18); L.new(nz.outputs["Fac"],mr.inputs[0]); L.new(mr.outputs[0],b.inputs["Roughness"])
    if bump:
        nb=N.new("ShaderNodeTexNoise"); nb.inputs["Scale"].default_value=bs; nb.inputs["Detail"].default_value=5; L.new(tc.outputs["Object"],nb.inputs["Vector"])
        bp=N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=.01; L.new(nb.outputs["Fac"],bp.inputs["Height"]); L.new(bp.outputs[0],b.inputs["Normal"])
    if img:
        ti=N.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(img,check_existing=True); ti.extension="EXTEND"
        if emit: L.new(ti.outputs[0],b.inputs["Emission Color"]); b.inputs["Base Color"].default_value=(.01,.01,.01,1)
        else: L.new(ti.outputs[0],b.inputs["Base Color"])
    if emit:
        b.inputs["Emission Strength"].default_value=emit
        if not img: b.inputs["Emission Color"].default_value=(*(ecol or col),1)
    if alpha<1: b.inputs["Alpha"].default_value=alpha
    _M[n]=M; return M
def emis(n): return bpy.data.materials[n].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def ob(n,me,m=None,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1),par=None,smooth=None):
    o=bpy.data.objects.new(n,me); link(o); o.location=loc; o.rotation_euler=rot; o.scale=sc
    if m and not me.materials: me.materials.append(m)
    if par: o.parent=par
    return o
def _bm(f,smooth):
    b=bmesh.new(); f(b); me=bpy.data.meshes.new("m"); b.to_mesh(me); b.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return me
def box(sx,sy,sz,m=None,loc=(0,0,0),rot=(0,0,0),bev=.01,par=None,n="box"):
    def f(b):
        bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(sx,sy,sz),verts=b.verts)
        if bev: bmesh.ops.bevel(b,geom=list(b.edges),offset=min(bev,min(sx,sy,sz)*.45),segments=2,affect="EDGES",profile=.6)
    return ob(n,_bm(f,False),m,loc,rot,par=par)
def cyl(r,h,m=None,loc=(0,0,0),rot=(0,0,0),r2=None,seg=32,bev=0,par=None,n="cyl"):
    def f(b):
        bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
        if bev: bmesh.ops.bevel(b,geom=[e for e in b.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=bev,segments=2,affect="EDGES")
    me=_bm(f,True); o=ob(n,me,m,loc,rot,par=par)
    me.shade_smooth() if False else None
    for p in me.polygons: p.use_smooth=len(p.vertices)<=4
    return o
def esf(r,m=None,loc=(0,0,0),sc=(1,1,1),seg=24,par=None,n="esf"):
    return ob(n,_bm(lambda b:bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2,radius=r),True),m,loc,sc=sc,par=par)
def plano(w,h,m=None,loc=(0,0,0),rot=(0,0,0),par=None,n="plano"):
    me=bpy.data.meshes.new(n); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    uv=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    return ob(n,me,m,loc,rot,par=par)
def torno(prof,m=None,loc=(0,0,0),rot=(0,0,0),seg=48,par=None,n="torno",sc=(1,1,1)):
    vs=[];fs=[]
    for r,z in prof:
        for i in range(seg): a=2*math.pi*i/seg; vs.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(seg): k=(i+1)%seg; fs.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs)
    for p in me.polygons: p.use_smooth=True
    return ob(n,me,m,loc,rot,sc=sc,par=par)
def perfil(pts,w,m=None,loc=(0,0,0),rot=(0,0,0),bev=.012,par=None,n="perfil"):
    """extruye perfil (y,z) a lo ancho en x"""
    def f(b):
        a=[b.verts.new((-w/2,y,z)) for y,z in pts]; c=[b.verts.new((w/2,y,z)) for y,z in pts]; k=len(pts)
        b.faces.new(a); b.faces.new(c[::-1])
        for i in range(k): b.faces.new((a[i],c[i],c[(i+1)%k],a[(i+1)%k]))
        bmesh.ops.recalc_face_normals(b,faces=b.faces)
        if bev: bmesh.ops.bevel(b,geom=list(b.edges),offset=bev,segments=2,affect="EDGES")
    return ob(n,_bm(f,False),m,loc,rot,par=par)
def tubo(pts,r,m=None,cyc=False,n="tubo",par=None,res=4,kind="NURBS"):
    cu=bpy.data.curves.new(n,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    s=cu.splines.new(kind); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=cyc
    if kind=="NURBS": s.order_u=4; s.use_endpoint_u=not cyc
    if m: cu.materials.append(m)
    o=bpy.data.objects.new(n,cu); link(o)
    if par: o.parent=par
    return o
def unir(objs,n):
    """une objetos en una sola malla (coordenadas de mundo)"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); mats=[]; b=bmesh.new(); uvs=b.loops.layers.uv.new("UVMap")
    for o in objs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        mp=[]
        for s in (me.materials or [None]):
            if s not in mats: mats.append(s)
            mp.append(mats.index(s))
        if not me.uv_layers: me.uv_layers.new(name="UVMap")
        else: me.uv_layers[0].name="UVMap"
        for p in me.polygons: p.material_index=mp[min(p.material_index,len(mp)-1)]
        b.from_mesh(me); bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(n); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    for o in objs: bpy.data.objects.remove(o,do_unlink=True)
    return me
def luz(t,e,c=(1,1,1),loc=(0,0,0),at=None,size=.5,sy=None,par=None,n="luz",ang=60,blend=.5,sh=True,rot=None):
    d=bpy.data.lights.new(n,t); d.energy=e; d.color=c; d.use_shadow=sh
    if t=="AREA":
        d.size=size
        if sy: d.shape="RECTANGLE"; d.size_y=sy
    elif t=="SPOT": d.spot_size=math.radians(ang); d.spot_blend=blend; d.shadow_soft_size=size
    elif t=="POINT": d.shadow_soft_size=size
    o=bpy.data.objects.new(n,d); link(o); o.location=loc
    if at is not None: o.rotation_euler=(V(at)-V(loc)).to_track_quat("-Z","Y").to_euler()
    if rot: o.rotation_euler=rot
    if par: o.parent=par
    return o
def camara():
    c=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); link(c); bpy.context.scene.camera=c; c.data.clip_start=.02; c.data.clip_end=2000; c.data.sensor_fit="VERTICAL"; c.data.sensor_height=36; return c
def mundo(col,s=1):
    w=bpy.data.worlds.new("w"); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(*col,1); w.node_tree.nodes["Background"].inputs[1].default_value=s; return w
def ajustes(w=720,h=1280,samp=16,rt=True,glare=.35):
    S=bpy.context.scene; S.render.engine="BLENDER_EEVEE_NEXT"; e=S.eevee; e.taa_render_samples=samp; e.use_raytracing=rt
    e.ray_tracing_options.resolution_scale="4"; e.shadow_ray_count=1; e.shadow_step_count=4; e.shadow_resolution_scale=.6; e.shadow_pool_size="512"
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.fps=30; S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95
    S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Punchy"; S.render.use_persistent_data=True
    S.use_nodes=True; nt=S.node_tree; nt.nodes.clear(); a=nt.nodes.new("CompositorNodeRLayers"); g=nt.nodes.new("CompositorNodeGlare"); c=nt.nodes.new("CompositorNodeComposite")
    g.glare_type="BLOOM"; g.quality="MEDIUM"; g.inputs["Threshold"].default_value=1.2; g.inputs["Strength"].default_value=glare; g.inputs["Size"].default_value=.55
    nt.links.new(a.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],c.inputs[0])
# ---------- matemática ----------
def ss(t,a,b):
    if a==b: return float(t>=a)
    x=max(0,min(1,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return a+(b-a)*k
def vl(a,b,k): return V(a).lerp(V(b),k)
def nz(t,s=0): return noise.noise(V((t,s*7.31+.5,s*3.1)))
def cam_a(c,pos,at,lens=50,foco=None,f=2.8,shake=0,t=0,roll=0):
    pos=V(pos); at=V(at)
    j=lambda s,q:nz(t*q,s)*shake
    pos=pos+V((j(1,1.1)+j(4,9)*.35,j(2,1.0),j(3,1.2)+j(5,8)*.35))*.05; at=at+V((j(6,.9),j(7,.8),j(8,1)))*.03
    q=(at-pos).to_track_quat("-Z","Y"); q=q@Quaternion((0,0,1),math.radians(roll+j(9,1.3)*.8))
    c.location=pos; c.rotation_mode="QUATERNION"; c.rotation_quaternion=q; c.data.lens=lens
    c.data.dof.use_dof=bool(f)
    if f: c.data.dof.focus_distance=((V(foco) if foco is not None else at)-pos).length; c.data.dof.aperture_fstop=f
# ---------- personaje ----------
class Actor:
    def __init__(s,n,loc=(0,0,0),rz=0,blend=True):
        if blend:
            with bpy.data.libraries.load(WORK+n+".blend") as (a,b): b.objects=[x for x in a.objects if x==n or x.startswith(n+".")]
            for o in b.objects: link(o)
        s.n=n; s.rig=bpy.data.objects[n]; s.body=bpy.data.objects[n+".body"]; s.kb=s.body.data.shape_keys.key_blocks
        s.rig.location=loc; s.rig.rotation_euler=(0,0,rz); s.B=s.rig.data.bones
        s.rest={b.name:b.matrix_local.copy() for b in s.B}; s.par={b.name:(b.parent.name if b.parent else None) for b in s.B}
        s.hijos={}
        for k,p in s.par.items(): s.hijos.setdefault(p,[]).append(k)
        for pb in s.rig.pose.bones: pb.rotation_mode="QUATERNION"
        s.reset()
    def reset(s): s.bas={}; s._c={}
    def pm(s,b):
        if b in s._c: return s._c[b]
        m=s.base(b)@s.bas.get(b,Matrix()); s._c[b]=m; return m
    def base(s,b):
        p=s.par[b]
        return s.pm(p)@s.rest[p].inverted()@s.rest[b] if p else s.rest[b].copy()
    def inv(s,b):
        s._c.pop(b,None)
        for h in s.hijos.get(b,[]):
            if h in s._c: s.inv(h)
    def set(s,b,M): s.bas[b]=s.base(b).inverted()@M; s.inv(b)
    def gira(s,b,R):
        M=s.pm(b); h=M.translation.copy(); s.set(b,Matrix.Translation(h)@R.to_4x4()@Matrix.Translation(-h)@M)
    def rot(s,b,ax,deg): s.gira(b,Matrix.Rotation(math.radians(deg),4,V(ax)))
    def dir(s,b): return s.pm(b).to_3x3().col[1].normalized()
    def cab(s,b): return s.pm(b).translation.copy()
    def aim(s,b,d): s.gira(b,s.dir(b).rotation_difference(V(d).normalized()).to_matrix())
    def palma(s,L):
        w=s.cab("wrist."+L); a=s.cab("finger2-1."+L)-w; c=s.cab("finger5-1."+L)-w; n=a.cross(c).normalized(); return n if L=="R" else -n
    def brazo(s,L,T,polo=(0,.2,-1),mano=None,palma=None):
        """IK 2 huesos en espacio armadura; mano=dirección de los dedos, palma=normal de la palma"""
        T=V(T); S=s.cab("upperarm01."+L); r=lambda b:s.rest[b].translation
        l1=(r("lowerarm01."+L)-r("upperarm01."+L)).length; l2=(r("wrist."+L)-r("lowerarm01."+L)).length
        d=T-S; D=min(d.length,(l1+l2)*.995); d.normalize(); ca=(l1*l1+D*D-l2*l2)/(2*l1*D); a=math.acos(max(-1,min(1,ca)))
        p=V(polo); p=(p-d*p.dot(d)).normalized(); E=S+d*(l1*math.cos(a))+p*(l1*math.sin(a))
        s.aim("upperarm01."+L,E-S); s.aim("lowerarm01."+L,S+d*D-E)
        if mano:
            s.aim("wrist."+L,mano)
            if palma:
                ax=s.dir("wrist."+L); n=s.palma(L); q=V(palma); q=(q-ax*q.dot(ax)).normalized(); n=(n-ax*n.dot(ax)).normalized()
                an=math.atan2(ax.dot(n.cross(q)),n.dot(q)); fa=s.dir("lowerarm02."+L)
                w=s.pm("wrist."+L).copy(); s.gira("lowerarm02."+L,Matrix.Rotation(an*.5,3,fa)); w2=Matrix.Rotation(an,3,ax).to_4x4(); h=s.cab("wrist."+L)
                R=(w2@w.to_3x3().to_4x4()); R.translation=h; s.set("wrist."+L,R)
    def dedos(s,L,c=.3,pulgar=.2,sep=0,indice=None):
        for f in range(2,6):
            k=indice if (f==2 and indice is not None) else c
            for j,g in ((1,55),(2,75),(3,45)):
                b=f"finger{f}-{j}.{L}"; d=s.dir(b); s.rot(b,d.cross(s.palma(L)),g*k)
        for j,g in ((1,25),(2,35),(3,40)):
            b=f"finger1-{j}.{L}"; d=s.dir(b); s.rot(b,d.cross(s.palma(L)),g*pulgar)
    def sentar(s,incl=6):
        for L,x in (("L",.14),("R",-.14)):
            s.aim("upperleg01."+L,(x,-1,-.08)); s.aim("lowerleg01."+L,(0,.08,-1)); s.aim("foot."+L,(0,-1,-.35))
        for b in ("spine05","spine04","spine03","spine02","spine01"): s.rot(b,(1,0,0),incl/5)
    def respira(s,t,k=1,v=.28):
        q=math.sin(t*2*math.pi*v); s.rot("spine02",(1,0,0),-1.1*k*q); s.rot("neck01",(1,0,0),1.0*k*q)
        for L,x in (("L",1),("R",-1)): s.rot("clavicle."+L,(0,1,0),-1.6*k*q*x)
    def cabeza(s,yaw=0,pit=0,roll=0,t=0,vivo=1):
        yaw+=nz(t*.6,1)*4*vivo; pit+=nz(t*.55,2)*3*vivo; roll+=nz(t*.4,3)*2.5*vivo
        for b,k in (("neck01",.2),("neck02",.2),("neck03",.15),("head",.45)):
            s.rot(b,(0,0,1),yaw*k); s.rot(b,(1,0,0),pit*k); s.rot(b,(0,1,0),roll*k)
    def cara(s,e,t=0,mira=(0,0),blink=True,seed=0):
        e=dict(e); g=lambda k,v:e.__setitem__(k,e.get(k,0)+v)
        mx=mira[0]+(round(nz(int(t*1.7)*1.37,seed+5)*3)/3)*3; my=mira[1]+(round(nz(int(t*1.7)*2.1,seed+6)*2)/2)*2
        for L in "LR":
            s.rot("eye."+L,(0,0,1),mx); s.rot("eye."+L,(1,0,0),my)
        c=0
        if blink:
            p=2.9; k=int((t+seed)/p); x=(t+seed)-k*p-(.6+.9*abs(nz(k*1.7,seed))*2); c=max(0,1-abs(x)/.09) if abs(x)<.09 else 0
        down=max(0,my)/30*.55
        for q in ("left","right"):
            if c+down>0: g(f"eye-{q}-closure",max(c,down)); 
            if c>.3: e[f"eye-{q}-opened-up"]=0
        for k in s.kb:
            if k.name.startswith("x_"): k.value=max(0,min(1.3,e.get(k.name[2:],0)))
    def aplicar(s):
        for b in s.B:
            pb=s.rig.pose.bones[b.name]; pb.matrix_basis=s.bas.get(b.name,Matrix())
    def mundo(s,b,off=(0,0,0)): return (s.rig.matrix_basis@s.pm(b))@V(off)
def par2(a,b=None):
    return {**a}
def cejas(**k):
    o={}
    for n,v in k.items():
        for q in ("left","right"): o[f"eyebrows-{q}-{n.replace('_','-')}"]=v
    return o
def ojos(**k):
    o={}
    for n,v in k.items():
        for q in ("left","right"): o[f"eye-{q}-{n.replace('_','-')}"]=v
    return o
EX={
 "calma":{**cejas(down=.15),"mouth-compression":.1},
 "shock":{**cejas(inner_up=.9,up=.5),**ojos(opened_up=1.25),"mouth-open":.40,"mouth-protusion":.15,"nose-left-dilatation":.6,"nose-right-dilatation":.6},
 "tenso":{**cejas(down=.55,inner_up=.35),**ojos(opened_up=.35),"mouth-compression":.55,"nose-left-dilatation":.4,"nose-right-dilatation":.4},
 "miedo":{**cejas(inner_up=1,down=.15),**ojos(opened_up=.75),"mouth-parling":.35,"mouth-open":.08,"mouth-depression-retraction":.25},
 "duda":{**cejas(down=.75),"eyebrows-right-extern-up":.7,**ojos(slit=.45),"mouth-compression":.3,"mouth-part-later":.0},
 "decide":{**cejas(down=.8),**ojos(slit=.3),"mouth-compression":.7,"nose-left-dilatation":.3,"nose-right-dilatation":.3},
 "habla":{**cejas(down=.55),"mouth-open":.2},
 "alivio":{**cejas(inner_up=.55),**ojos(closure=1),"mouth-parling":.4,"mouth-open":.1,"mouth-corner-puller":.18},
 "sereno":{**cejas(inner_up=.2),"mouth-corner-puller":.32,"mouth-compression":.1},
}
def mezcla(a,b,k):
    a=EX[a] if isinstance(a,str) else a; b=EX[b] if isinstance(b,str) else b
    return {q:a.get(q,0)*(1-k)+b.get(q,0)*k for q in set(a)|set(b)}
