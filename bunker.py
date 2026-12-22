import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
def materiales():
    mat("pared",(.52,.56,.44),.6,bump=.25,bs=90,var=.18,vs=1.3); mat("zocalo",(.07,.17,.15),.42,bump=.2,bs=90,var=.25,vs=2)
    mat("concreto",(.30,.31,.30),.85,bump=.5,bs=26,var=.3,vs=2.2); mat("consola",(.42,.47,.42),.42,bump=.12,bs=240,var=.14,vs=3,spec=.5)
    mat("consola2",(.13,.16,.16),.4,bump=.12,bs=240,var=.2,vs=3); mat("metal",(.55,.57,.58),.32,1,var=.25,vs=8); mat("tubo1",(.55,.33,.08),.4,.2,var=.3,vs=5)
    mat("negro",(.015,.016,.018),.35); mat("goma",(.02,.02,.022),.6); mat("madera",(.20,.085,.032),.34,bump=.1,bs=40,var=.45,vs=3,coat=.25)
    mat("tapete",(.018,.10,.065),.75,bump=.3,bs=500); mat("papel",(.78,.74,.64),.8,bump=.05,bs=120); mat("rojo",(.52,.012,.008),.22,coat=.6)
    mat("crema",(.75,.70,.55),.4); mat("dorado",(.8,.5,.13),.28,1); mat("vidrio",(.5,.6,.6),.05,coat=1,alpha=.22); mat("tela",(.105,.115,.05),.85,bump=.3,bs=700); mat("cinta",(.45,.01,.01),.6)
    mat("luzt",(.8,.95,1),emit=9,ecol=(.80,.95,1)); mat("lampv",(.05,.28,.14),.18,coat=1); mat("bomb",(1,.8,.5),emit=20,ecol=(1,.72,.38)); mat("te",(.42,.11,.015),.08,coat=1,emit=.25,ecol=(.6,.16,.02))
    for i,c in enumerate([(.1,1,.35),(1,.6,.05),(.15,.65,1),(1,.05,.02)]): mat(f"led{i}",c,.3,emit=6,ecol=c); mat(f"ledm{i}",tuple(x*.12 for x in c),.3)
    for k in range(4): mat(f"crt{k}",(0,0,0),.12,emit=2.2,img=TEX+f"crt{k}.png",coat=1)
    mat("mapa",(0,0,0),.4,emit=1.7,img=TEX+"mapa.jpg"); mat("start",(0,0,0),.4,emit=3,img=TEX+"start.png"); mat("espera",(0,0,0),.4,emit=1.6,img=TEX+"espera.png")
    mat("arco",(1,.08,.03),emit=14,ecol=(1,.07,.02)); mat("arcom",(1,.2,.05),emit=5,ecol=(1,.12,.03)); mat("cabeza",(1,.9,.8),emit=40,ecol=(1,.75,.55)); mat("baliza",(.5,.01,.01),.15,emit=2,ecol=(1,.03,.01))
    mat("afiche",(1,1,1),.6,img=TEX+"afiche.png"); mat("reloj",(1,1,1),.4,img=TEX+"reloj.png")
    # piso: linóleo a cuadros con brillo
    M=mat("piso",(.2,.2,.18),.22); nt=M.node_tree; N=nt.nodes; b=N["Principled BSDF"]; tc=N.new("ShaderNodeTexCoord"); ck=N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value=2.2
    ck.inputs[1].default_value=(.20,.22,.18,1); ck.inputs[2].default_value=(.085,.12,.10,1); nt.links.new(tc.outputs["Object"],ck.inputs[0]); nt.links.new(ck.outputs[0],b.inputs["Base Color"])
    nn=N.new("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value=3; nn.inputs["Detail"].default_value=7; mr=N.new("ShaderNodeMapRange"); mr.inputs[3].default_value=.12; mr.inputs[4].default_value=.5; nt.links.new(tc.outputs["Object"],nn.inputs["Vector"]); nt.links.new(nn.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs["Roughness"])
m=lambda n:lib._M[n]
def crt(p,x,y,z,k,rx=-.12,s=1,caja="consola"):
    """monitor de tubo: caja con marco y pantalla abombada, mirando a +Y"""
    g=[box(.46*s,.40*s,.38*s,m(caja),(x,y,z),(rx,0,0),.03),box(.40*s,.03,.32*s,m("negro"),(x,y+.20*s,z+.0),(rx,0,0),.012)]
    def f(b):
        bmesh.ops.create_grid(b,x_segments=10,y_segments=8,size=.5)
        for v in b.verts: v.co.z=-.12*(v.co.x**2+v.co.y**2)
    me=lib._bm(f,True); uv=me.uv_layers.new()
    for l in me.loops: c=me.vertices[l.vertex_index].co; uv.data[l.index].uv=(c.x+.5,c.y+.5)
    g.append(ob("scr",me,m(f"crt{k}"),(x,y+.222*s,z+.0),(math.pi/2+rx,0,math.pi),(.35*s,.27*s,1))); return g
def consola(seed):
    r=random.Random(seed); w=1.7; g=[]
    g.append(perfil([(.45,0),(.45,.62),(.50,.70),(.12,.80),(-.10,1.02),(-.42,1.02),(-.42,0)],w,m("consola"),bev=.018))
    g.append(box(w-.1,.02,.5,m("consola2"),(0,.455,.30),bev=.004))
    g.append(box(w-.12,.33,.012,m("consola2"),(0,.31,.765),(math.atan2(-.10,.38),0,0),.004))
    for i in range(3): g+=crt(None,-.54+i*.54,-.17,1.16,r.randrange(4))
    for i in range(26):
        x=-.74+(i%13)*.123; y=.40-(i//13)*.07; z=.70+(.5-y)*.263+.013; on=r.random()>.45; k=r.randrange(4)
        g.append(box(.05,.035,.018,m(f"led{k}" if on else f"ledm{k}"),(x,y,z),(-.257,0,0),.005))
    g.append(box(.46,.13,.03,m("crema"),(0,.23,.80),(-.257,0,0),.008))
    for a in range(4):
        for b in range(12): g.append(box(.028,.022,.014,m("negro"),(-.2+b*.036,.275-a*.03,.812+a*.0075),(-.257,0,0),.004))
    for i in range(4): g.append(cyl(.024,.03,m("negro"),(.42+i*.085,.22,.81),(-.257,0,0),bev=.004))
    return unir(g,f"consola{seed}")
def rack(seed):
    r=random.Random(seed+50); g=[box(.84,.6,2.15,m("consola"),(0,0,1.08),bev=.02),box(.74,.02,1.95,m("consola2"),(0,-.30,1.1),bev=.004)]
    if seed%2:
        for z in (1.72,1.72):
            pass
        for x in (-.18,.18):
            g+=[cyl(.155,.03,m("metal"),(x,-.325,1.68),(math.pi/2,0,0)),cyl(.12,.034,m("goma"),(x,-.327,1.68),(math.pi/2,0,0)),cyl(.045,.05,m("metal"),(x,-.33,1.68),(math.pi/2,0,0))]
        g.append(box(.3,.05,.12,m("negro"),(0,-.32,1.40)))
        z0=1.2
    else: z0=1.95
    z=z0
    while z>.3:
        t=r.randrange(4); h=.16
        g.append(box(.70,.025,h-.015,m("consola"),(0,-.312,z),bev=.004))
        if t==0:
            for i in range(9):
                k=r.randrange(4); g.append(cyl(.014,.02,m(f"led{k}" if r.random()>.4 else f"ledm{k}"),(-.28+i*.07,-.33,z+.03),(math.pi/2,0,0),seg=12))
            for i in range(9): g.append(box(.016,.03,.03,m("metal"),(-.28+i*.07,-.33,z-.03),bev=.003))
        elif t==1:
            for i in range(3): g+=[cyl(.055,.02,m("crema"),(-.2+i*.2,-.328,z),(math.pi/2,0,0),seg=24),box(.004,.004,.045,m("negro"),(-.2+i*.2,-.34,z+.01),(0,r.uniform(-.9,.9),0),0)]
        elif t==2:
            for i in range(12): g.append(box(.035,.01,.1,m("negro"),(-.29+i*.053,-.325,z),bev=.002))
        else:
            g.append(box(.3,.012,.1,m("led1" if r.random()>.5 else "led0"),(-.15,-.326,z),bev=.004)); g+=[cyl(.026,.03,m("negro"),(.12+i*.09,-.33,z),(math.pi/2,0,0),seg=20) for i in range(3)]
        z-=h
    return unir(g,f"rack{seed}")
def silla():
    g=[box(.46,.46,.07,m("goma"),(0,0,.47),bev=.03),box(.42,.06,.42,m("goma"),(0,.25,.86),(.12,0,0),.03),cyl(.03,.4,m("metal"),(0,0,.25)),box(.05,.03,.4,m("metal"),(0,.27,.62))]
    for i in range(5): a=i*math.tau/5; g.append(box(.28,.04,.03,m("metal"),(math.cos(a)*.15,math.sin(a)*.15,.06),(0,0,a)))
    return unir(g,"silla")
def telefono():
    base=bpy.data.objects.new("tel",None); link(base)
    g=[perfil([(-.10,0),(-.115,.012),(-.075,.055),(-.02,.10),(.065,.105),(.10,.04),(.105,0)],.21,m("rojo"),bev=.020)]
    an=math.atan2(.045,.055); c=V((0,-.055,.078)); R=(math.pi*.5-an*0-1.0,0,0); rt=(.87,0,0)
    Rm=Matrix.Rotation(.75,4,"X"); 
    g+=[cyl(.064,.012,m("crema"),c,(.75,0,0),bev=.003)]
    n=Rm@V((0,0,1)); d=cyl(.058,.007,m("metal"),c+n*.012,(.75,0,0),bev=.002); g.append(d)
    for i in range(10):
        a=math.radians(60+i*28); q=c+n*.0165+Rm@V((math.cos(a)*.040,math.sin(a)*.040,0)); g.append(cyl(.0095,.002,m("negro"),q,(.75,0,0),seg=18))
    g.append(cyl(.022,.004,m("crema"),c+n*.017,(.75,0,0)))
    for x in (-.062,.062): g+=[box(.02,.06,.03,m("rojo"),(x,.045,.112),bev=.007)]
    me=unir(g,"telbase"); [setattr(p,"use_smooth",True) for p in me.polygons]; me.set_sharp_from_angle(angle=math.radians(38)); ob("telbase",me,par=base)
    h=bpy.data.objects.new("auricular",None); link(h)
    g=[tubo([(-.085,0,-.012),(-.075,0,.012),(-.03,0,.028),(.03,0,.028),(.075,0,.012),(.085,0,-.012)],.0135,m("rojo"),res=6)]
    for s in (-1,1): g+=[torno([(0,-.034),(.026,-.034),(.030,-.028),(.029,-.014),(.018,.004),(.008,.010),(0,.011)],m("rojo"),(s*.086,0,-.004),(0,s*-.15,0)),cyl(.022,.003,m("negro"),(s*.0905,0,-.0385),(0,s*-.15,0))]
    ob("auri",unir(g,"auri"),par=h); h.parent=base; h.location=(0,.045,.145)
    cu=bpy.data.curves.new("cable","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.0026; cu.bevel_resolution=2; s=cu.splines.new("POLY"); s.points.add(419); cu.materials.append(m("rojo")); link(bpy.data.objects.new("cable",cu))
    return base
def cable(p0,p1,caida=.10):
    s=bpy.data.objects["cable"].data.splines[0]; p0=V(p0);p1=V(p1); n=len(s.points)
    L=(p1-p0).length; f=lambda u:p0.lerp(p1,u)+V((0,0,-4*max(.02,caida-L*.12)*u*(1-u)))
    for i in range(n):
        u=i/(n-1); c=f(u); t=(f(min(1,u+.01))-f(max(0,u-.01))).normalized(); a=t.orthogonal().normalized(); a=(V((0,0,1)).cross(t)).normalized() if abs(t.z)<.98 else a; b=t.cross(a); w=u*math.tau*38; r=.0075*min(1,u*14,(1-u)*14)
        s.points[i].co=(*(c+a*math.cos(w)*r+b*math.sin(w)*r),1)
def gorra():
    g=[torno([(.105,0),(.107,.045)],m("cinta"),sc=(.92,1.08,1)),torno([(.107,.045),(.125,.062),(.142,.085),(.138,.098),(.10,.108),(.0,.112)],m("tela"),sc=(.95,1.1,1)),torno([(.108,.0),(.1095,.004),(.108,.008)],m("dorado"),sc=(.92,1.08,1))]
    b=esf(.012,m("dorado"),(0,-.118,.026),(1.2,.4,1)); g.append(b)
    vs=[];fs=[]
    for i in range(17):
        a=math.radians(200+i*140/16); e=math.sin((i/16)*math.pi)
        for k in range(5): r=k/4; vs.append((math.cos(a)*(.097+.0*r)*1,math.sin(a)*(.113)-r*.052*e,.006-r*.030*e-.01*r*r))
    for i in range(16):
        for k in range(4): fs.append((i*5+k,i*5+k+1,(i+1)*5+k+1,(i+1)*5+k))
    me=bpy.data.meshes.new("vis"); me.from_pydata(vs,[],fs); o=ob("vis",me,m("negro"))
    for p in me.polygons: p.use_smooth=True
    md=o.modifiers.new("s","SOLIDIFY"); md.thickness=.003; g.append(o)
    return unir(g,"gorra")
MAPW,MAPH=5.8,5.8*1115/2480; MAPC=V((0,-8.86,2.02))
def en_mapa(px,py,d=.03): return V((MAPC.x+MAPW/2-px/2480*MAPW,MAPC.y+d,MAPC.z+MAPH/2-py/1115*MAPH))
def arcos():
    r=random.Random(3)
    def arc(n,a,b,h,rad,mt,d=.05):
        p=[a.lerp(b,i/40)+V((0,d*math.sin(math.pi*i/40)*3,h*4*(i/40)*(1-i/40))) for i in range(41)]; o=tubo(p,rad,m(mt),n=n,res=1,kind="POLY"); o.data.bevel_factor_mapping_end="SPLINE"; return p
    A={}
    for i in range(5): A[i]=arc(f"arco{i}",en_mapa(350+i*34,428+(i%2)*30),en_mapa(2010+(i%3)*22,330+i*16),.40-i*.055,.011,"arco",.04); esf(.034,m("cabeza"),A[i][0],n=f"cab{i}",seg=12)
    for i in range(46): arc(f"mas{i}",en_mapa(r.uniform(250,640),r.uniform(420,560)),en_mapa(r.uniform(1880,2420),r.uniform(230,470)),r.uniform(.12,.42),.006,"arcom",.03)
    bpy.context.scene["arcos"]=[c for i in range(5) for p in A[i] for c in p]
def uniforme(n):
    s=bpy.data.objects[n+".male_elegantsuit01"]; M=s.material_slots[0].material; nt=M.node_tree
    for x in nt.nodes:
        if x.type=="TEX_IMAGE" and "iffuse" in (x.label or x.name): x.image=bpy.data.images.load(TEX+"uniforme.png",check_existing=True)
    b=next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=.82; b.inputs["Specular IOR Level"].default_value=.25; b.inputs["Sheen Weight"].default_value=.12
    tc=nt.nodes.new("ShaderNodeTexCoord"); w=nt.nodes.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value=900; bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.25; bp.inputs["Distance"].default_value=.002
    nt.links.new(tc.outputs["UV"],w.inputs["Vector"]); nt.links.new(w.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs[0],b.inputs["Normal"])
OJO={"petrov":"grey","of1":"blue","of2":"brownlight"}; PELO={"petrov":(1,1.5),"of1":(1,1.0),"of2":(.12,1.0)}
def retoque(n):
    MP=__import__("glob").glob("D:/herramientas/blender-*/portable/extensions/.user/user_default/mpfb/data")[0]
    nt=bpy.data.materials[n+".high-poly"].node_tree; t=next(x for x in nt.nodes if x.type=="TEX_IMAGE"); t.image=bpy.data.images.load(f"{MP}/eyes/materials/{OJO[n]}_eye.png",check_existing=True)
    p=next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED"); p.inputs["Roughness"].default_value=.12; p.inputs["Coat Weight"].default_value=1; p.inputs["Coat Roughness"].default_value=.02; nt.links.new(t.outputs[0],p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value=.04
    h=next(x for x in bpy.data.materials if x.name.startswith(n+".short")).node_tree; p=next(x for x in h.nodes if x.type=="BSDF_PRINCIPLED"); l=p.inputs["Base Color"].links[0].from_socket
    hs=h.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value,hs.inputs["Value"].default_value=PELO[n]; h.links.new(l,hs.inputs["Color"]); h.links.new(hs.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.7; p.inputs["Specular IOR Level"].default_value=.12
    for nm in (".teeth_base",):
        d=bpy.data.materials[n+nm].node_tree; q=next(x for x in d.nodes if x.type=="BSDF_PRINCIPLED"); l=q.inputs["Base Color"].links[0].from_socket; hv=d.nodes.new("ShaderNodeHueSaturation"); hv.inputs["Value"].default_value=.8; hv.inputs["Saturation"].default_value=1.25; d.links.new(l,hv.inputs["Color"]); d.links.new(hv.outputs[0],q.inputs["Base Color"])
    g=next(x for x in bpy.data.materials[n+".body"].node_tree.nodes if x.type=="GROUP"); g.inputs["Pore strength"].default_value=.42; g.inputs["Pore scale"].default_value=1500; g.inputs["SSS strength"].default_value=.13; g.inputs["Roughness"].default_value=.43; g.inputs["Contrast"].default_value=.10; g.inputs["colorMixInStrength"].default_value=.02
    if n=="petrov":
        t=next(x for x in g.node_tree.nodes if x.type=="TEX_IMAGE" and "diffuse" in x.name.lower()+x.label.lower()); t.image=bpy.data.images.load(TEX+"piel_petrov.jpg",check_existing=True)
def pegar(A,objs_fn,hueso,punto,dirr,ropa=True):
    """raycast sobre la ropa en reposo; crea pieza y la cuelga del hueso"""
    s=bpy.data.objects[A.n+(".male_elegantsuit01" if ropa else ".body")]; dg=bpy.context.evaluated_depsgraph_get(); ev=s.evaluated_get(dg); mi=s.matrix_world.inverted()
    ok,p,nr,_=ev.ray_cast(mi@V(punto),(mi.to_3x3()@V(dirr)).normalized())
    if not ok: print("SIN IMPACTO",A.n,hueso,punto); return None
    p=s.matrix_world@p; nr=(s.matrix_world.to_3x3()@nr).normalized(); o=objs_fn(); up=V((0,0,1)) if abs(nr.z)<.8 else V((0,-1,0))
    z=nr; x=up.cross(z).normalized(); y=z.cross(x); o.matrix_world=Matrix((( *(x),),( *(y),),( *(z),))).transposed().to_4x4(); o.matrix_world.translation=p
    Mw=o.matrix_world.copy(); Mw.translation=p; pb=A.rig.pose.bones[hueso]; o.parent=A.rig; o.parent_type="BONE"; o.parent_bone=hueso
    o.matrix_parent_inverse=(A.rig.matrix_world@pb.matrix@Matrix.Translation((0,pb.bone.length,0))).inverted(); o.matrix_world=Mw; o.matrix_basis=Mw; return o
def insignias(A,rango=2):
    n=A.n; bpy.context.view_layer.update()
    for L,x in (("L",1),("R",-1)):
        def ch():
            g=[box(.052,.125,.007,m("tela"),bev=.003),box(.012,.126,.0085,m("cinta"),(-.012,0,.0004),bev=.001),box(.012,.126,.0085,m("cinta"),(.012,0,.0004),bev=.001)]
            for k in range(rango): g.append(torno([(0,.004),(.008,.001)],m("dorado"),(0,-.03+k*.03,.004),seg=10))
            g.append(cyl(.006,.004,m("dorado"),(0,.05,.006),seg=16)); return ob("char",unir(g,"char"))
        sh=A.rest["upperarm01."+L].translation; o=pegar(A,ch,"shoulder01."+L,(sh.x-x*.035,sh.y+.005,sh.z+.4),(0,0,-1))
        if o:   # orienta la charretera hacia el hombro
            Mw=o.matrix_basis.copy(); p=Mw.translation.copy(); d=V((x,0,-.32)).normalized(); z=V((x*.32,0,1)).normalized(); xx=d.cross(z); R=Matrix((xx,d,z)).transposed().to_4x4(); R.translation=p+z*.004; o.matrix_basis=R
    ch=A.rest["spine01"].translation; cols=[(.6,.05,.03),(.1,.25,.6),(.75,.55,.1),(.1,.4,.2),(.5,.1,.3),(.7,.7,.65)]
    def cin():
        g=[]
        for i in range(6): g.append(box(.026,.011,.004,mat(f"cin{i}",cols[i],.6),((i%3-1)*.027,.006-(i//3)*.0125,.002),bev=.001))
        return ob("cintas",unir(g,"cintas"))
    if rango>1: pegar(A,cin,"spine01",(.105,-1,ch.z+.02),(0,1,0))
def construir():
    limpiar(); lib._M.clear(); materiales(); random.seed(1)
    # sala
    box(12.4,14.4,.1,m("piso"),(0,-3,-.05),bev=0); box(12.4,14.4,.1,m("concreto"),(0,-3,4.05),bev=0)
    for z,h,mt,t in ((.6,1.2,"zocalo",.02),(2.6,2.8,"pared",0)):
        box(12,.1,h,m(mt),(0,-9.05+t,z),bev=0); box(12,.1,h,m(mt),(0,3.6-t,z),bev=0)
        for x in (-1,1): box(.1,14,h,m(mt),(x*(6.05-t),-3,z),bev=0)
    for y in (-4.6,-1.8,1.0): box(12,.34,.36,m("concreto"),(0,y,3.85),bev=.02); [box(.34,.34,4,m("concreto"),(x*5.88,y,2),bev=.02) for x in (-1,1)]
    for k,(x,rr,mt) in enumerate([(-4.9,.10,"tubo1"),(-4.62,.06,"metal"),(-4.45,.045,"zocalo"),(4.8,.13,"metal"),(4.5,.05,"tubo1")]): cyl(rr,14,m(mt),(x,-3,3.45+k%2*.05),(math.pi/2,0,0),seg=20)
    for x in (-2.2,2.2):
        for y in (-6,-3.2,-.4,2.3): box(1.5,.24,.07,m("consola"),(x,y,3.62),bev=.01); [cyl(.02,1.36,m("luzt"),(x,y+q,3.575),(0,math.pi/2,0),seg=12) for q in (-.055,.055)]
    # mapa
    box(MAPW+.3,.1,MAPH+.3,m("negro"),(0,-8.95,MAPC.z),bev=.02); o=plano(MAPW,MAPH,m("mapa"),MAPC,(math.pi/2,0,math.pi),n="mapa")
    box(2.5,.12,.72,m("negro"),(0,-8.9,3.70),bev=.02)
    for q in ("start","espera"): plano(2.36,.62,m(q),(0,-8.83,3.70),(math.pi/2,0,math.pi),n="s_"+q)
    arcos()
    cs=[consola(i) for i in range(3)]; si=silla(); i=0
    for y in (-6.2,-3.9):
        for x in (-3.9,-1.45,1.45,3.9): o=ob(f"con{i}",cs[i%3],loc=(x,y,0),rot=(0,0,0)); ob("sil",si,loc=(x+.1,y+1.0,0),rot=(0,0,.2*(i%3-1))); i+=1
    rk=[rack(i) for i in range(4)]
    for i,x in enumerate((-5.1,-4.2,-3.3,-2.4,-1.5,1.0,1.9,2.8)): ob(f"rack{i}",rk[(i*3)%4],loc=(x,3.15,0))
    for i,y in enumerate((-2.6,-1.6,.2,1.2)):
        for x in (-1,1): ob(f"rackl{i}{x}",rk[(i+x)%4],loc=(x*5.6,y,0),rot=(0,0,-x*math.pi/2))
    plano(.75,1.07,m("afiche"),(-.25,3.53,2.0),(math.pi/2,0,0),n="afiche")
    rl=bpy.data.objects.new("reloj",None); link(rl); rl.location=(-.25,3.5,3.0); plano(.52,.52,None,par=rl) if False else None
    cyl(.29,.05,m("negro"),(0,.0,0),(math.pi/2,0,0),par=rl,seg=64,bev=.01)
    d=ob("cara",lib._bm(lambda b:bmesh.ops.create_circle(b,cap_ends=True,segments=64,radius=.262),False),m("reloj"),(0,-.028,0),(math.pi/2,0,0),par=rl); uv=d.data.uv_layers.new()
    for l in d.data.loops: c=d.data.vertices[l.vertex_index].co; uv.data[l.index].uv=(c.x/.536+.5,c.y/.536+.5)
    for n,L,w,mt,y in (("hh",.13,.014,"negro",-.034),("mm",.19,.010,"negro",-.038),("seg",.21,.004,"rojo",-.042)):
        e=bpy.data.objects.new(n,None); link(e); e.parent=rl; e.location=(0,y,0); box(w,.003,L,m(mt),(0,0,L/2-.02),bev=.001,par=e)
    # puerta blindada
    box(1.0,.12,2.1,m("metal"),(4.3,3.5,1.05),bev=.03); o=ob("volante",bpy.data.meshes.new("x")); bpy.data.objects.remove(o); tubo([(4.3+math.cos(a*math.tau/24)*.2,3.38,1.15+math.sin(a*math.tau/24)*.2) for a in range(24)],.018,m("rojo"),cyc=True)
    # balizas
    for i,(x,y) in enumerate(((-1.9,-1.8),(1.9,-4.6))):
        torno([(0,-.17),(.05,-.165),(.085,-.12),(.09,0)],m("baliza"),(x,y,3.62)); cyl(.11,.05,m("negro"),(x,y,3.65))
    # escritorio del oficial (mira a -Y)
    g=[box(1.9,.86,.045,m("madera"),(0,-.62,.752),bev=.012),box(1.8,.03,.55,m("madera"),(0,-.98,.45),bev=.006)]
    for x in (-.70,.70): g+=[box(.42,.74,.70,m("madera"),(x,-.62,.375),bev=.01)]; g+=[box(.36,.015,.19,m("madera"),(x,-.245,.16+k*.215),bev=.008) for k in range(3)]; g+=[cyl(.012,.03,m("dorado"),(x,-.23,.16+k*.215),(math.pi/2,0,0),seg=16) for k in range(3)]
    ob("escritorio",unir(g,"escritorio")); box(.62,.46,.006,m("tapete"),(0,-.50,.778),bev=.002)
    for i,(x,y,r) in enumerate(((-.03,-.47,.06),(.02,-.49,-.05),(-.42,-.72,.4))): box(.21,.297,.002+.001*i,m("papel"),(x,y,.783+.0025*i),(0,0,r),bev=0,n="hoja")
    r=random.Random(2)
    for k in range(17): box(r.uniform(.09,.16),.0035,.0004,m("negro"),(.02-.012+r.uniform(-.008,.0),-.375-k*.0135,.7898),(0,0,-.05),bev=0,n="renglon")
    cyl(.0045,.14,m("negro"),(.17,-.44,.788),(0,math.pi/2,.7),seg=12)
    ob("gorra",gorra(),loc=(-.62,-.60,.777),rot=(0,0,2.7),sc=(1.15,1.15,1.15))
    # vaso de té con portavasos
    torno([(.0,.0),(.036,.0),(.038,.004),(.036,.055),(.038,.058)],m("metal"),(.30,-.76,.776)); torno([(0,.012),(.031,.012),(.032,.085)],m("te"),(.30,-.76,.776)); torno([(0,.0),(.031,.0)],m("te"),(.30,-.76,.861)); torno([(.034,.05),(.036,.112),(.0345,.112)],m("vidrio"),(.30,-.76,.776))
    # lámpara de escritorio verde
    torno([(0,0),(.085,0),(.09,.012),(.03,.025),(.012,.04),(.010,.33)],m("dorado"),(-.45,-.84,.776),n="lampA"); cu=perfil([(-.07,0),(-.066,.028),(-.035,.058),(.035,.058),(.066,.028),(.07,0),(.063,.0),(.03,.048),(-.03,.048),(-.063,.0)],.27,m("lampv"),(-.45,-.84,1.09),bev=.002,n="lampB"); cyl(.016,.2,m("bomb"),(-.45,-.84,1.11),(0,math.pi/2,0),seg=16,n="lampC")
    t=telefono(); t.location=(.50,-.52,.776); t.rotation_euler=(0,0,.42); bpy.context.view_layer.update()
    # monitor del oficial
    ob("mon",unir(crt(None,.02,-.98,.98,0,s=1.0,caja="consola2"),"mon"))
    bpy.data.objects["mon"].location=(-.02,.08,0); bpy.data.objects["mon"].hide_render=False
    ob("sillaP",si,loc=(0,.12,0)) 
    # personajes
    P=Actor("petrov"); O1=Actor("of1"); O2=Actor("of2")
    for A in (P,O1,O2): uniforme(A.n); retoque(A.n); insignias(A,3 if A is P else 2 if A is O2 else 1)
    for A in (O1,O2):
        for md in A.body.modifiers:
            if md.type=="SUBSURF": md.show_render=False
    for A in (P,O1,O2):
        for q in bpy.data.objects:
            if q.name.startswith(A.n+".") and "body" not in q.name:
                for md in q.modifiers:
                    if md.type=="SUBSURF" and not (A is P and any(z in q.name for z in ("high-poly","suit","short"))): md.show_render=False
    # pelo castaño canoso
    # luces
    for x in (-2.2,2.2):
        for y in (-5.8,-1.2,2.0): luz("AREA",95,(.78,.95,1),(x,y,3.5),(x,y,0),1.5,.4,n=f"techo_{x}_{y}",sh=y==-1.2)
    luz("AREA",70,(.25,.8,1),(0,-8.7,2.4),(0,0,1.2),6,2.4,n="l_mapa",sh=False)
    luz("AREA",9,(1,.68,.36),(-.45,-.84,1.075),(-.36,-.4,.2),.22,.08,n="l_lamp")
    luz("AREA",42,(1,.82,.62),(-1.5,-1.55,2.05),(0,-.05,1.2),.7,n="l_key"); luz("AREA",45,(.35,.75,1),(1.5,1.3,2.2),(0,0,1.25),.7,n="l_rim")
    for i,(x,y) in enumerate(((-1.9,-1.8),(1.9,-4.6))): luz("SPOT",0,(1,.05,.02),(x,y,3.45),(0,0,1),.12,n=f"bal{i}",ang=75,blend=.6)
    luz("POINT",0,(1,.06,.03),(0,-2.2,3.3),size=.5,n="rojo_amb",sh=False)
    mundo((.16,.25,.30),.55); camara(); ajustes(); bpy.context.scene.view_settings.exposure=.42
    bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=WORK+"bunker.blend")
if __name__=="__main__": construir(); print("OBJS",len(bpy.data.objects))
