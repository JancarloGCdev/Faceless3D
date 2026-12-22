import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from bunker import cable
import lib, os, json, numpy as np, wave
bpy.ops.wm.open_mainfile(filepath=WORK+"bunker.blend")
O=bpy.data.objects; S=bpy.context.scene; cam=O["cam"]
ZC=.555
P=Actor("petrov",blend=False); O1=Actor("of1",blend=False); O2=Actor("of2",blend=False)
def sienta(A,x,y,rz=0): A.rig.location=(x,y,ZC-A.rest["upperleg01.L"].translation.z); A.rig.rotation_euler=(0,0,rz)
sienta(P,0,.08); sienta(O1,-1.35,-2.95,0); sienta(O2,1.55,-2.95,0)
bpy.context.view_layer.update()
for A in (P,O1,O2): A.W=A.rig.matrix_world.copy(); A.mundo=(lambda A:lambda b,off=(0,0,0):(A.W@A.pm(b))@V(off))(A)
def a2(A,p): return A.W.inverted()@V(p)
AP=np.array(S["arcos"]).reshape(5,41,3)
BTEL=O["tel"].location.copy(); TELM=Matrix.Translation(BTEL)@Matrix.Rotation(O["tel"].rotation_euler.z,4,"Z"); AUR0=TELM@Matrix.Translation((0,.045,.145))
O["auricular"].parent=None; O["auricular"].rotation_mode="QUATERNION"
LUCES={o.name:o.data.energy for o in O if o.type=="LIGHT"}
w=wave.open(WORK+"voz.wav"); sr=w.getframerate(); ch=w.getnchannels(); sw=w.getsampwidth()
raw=w.readframes(w.getnframes()); x=np.frombuffer(raw,{2:np.int16,4:np.int32}.get(sw,np.int16)).astype(np.float32).reshape(-1,ch).mean(1); x/=np.abs(x).max()+1e-6
def voz(t):
    a=x[max(0,int((t-.03)*sr)):int((t+.03)*sr)]; return min(1,float(np.sqrt((a*a).mean()))*4.5) if len(a) else 0
def alarma(t,k=1,ncab=0,prog=None,muchos=0,mapa=1):
    """k=intensidad de alarma; prog=lista 0-1 por misil"""
    pul=.5+.5*math.sin(t*math.tau*1.25)
    for n,e in LUCES.items():
        d=O[n].data
        if n.startswith("techo"): d.energy=e*(1-.6*k)*(1+.04*nz(t*9,3))
        elif n=="l_mapa": d.energy=e*mapa
        elif n.startswith("bal"):
            i=int(n[-1]); d.energy=k*800; a=t*math.tau*.85+i*2.4; O[n].rotation_euler=(V((math.cos(a),math.sin(a),-.62))).to_track_quat("-Z","Y").to_euler()
        elif n=="rojo_amb": d.energy=k*(25+75*pul)
        elif n=="l_key": d.energy=e
    emis("luzt").default_value=9*(1-.8*k); emis("baliza").default_value=.6+k*14; emis("start").default_value=1.6+3.2*(1 if (t*2.5)%1<.62 else .12)
    O["s_start"].hide_render=k<.5; O["s_espera"].hide_render=k>=.5
    prog=prog or [0]*5
    for i in range(5):
        p=prog[i]; c=O[f"arco{i}"]; h=O[f"cab{i}"]; c.hide_render=h.hide_render=p<=0; c.data.bevel_factor_end=max(.001,p); q=min(39.999,p*40); j=int(q); h.location=V(AP[i][j]).lerp(V(AP[i][j+1]),q-j); h.scale=(1+.35*pul,)*3
    for i in range(46): o=O[f"mas{i}"]; v=ss(muchos,i/60,i/60+.25); o.hide_render=v<=0; o.data.bevel_factor_end=max(.001,v)
def sillaP(on=True):
    for q in "ABC": O["lamp"+q].hide_render=False
    O["sillaP"].hide_render=not on; O["mon"].hide_render=not on
def reloj(h): O["mm"].rotation_euler.y=h*math.tau; O["hh"].rotation_euler.y=h/12*math.tau; O["seg"].rotation_euler.y=int(h*3600)/60*math.tau
def aur_mesa(): O["auricular"].matrix_basis=AUR0
def cuelga_cable(): 
    M=O["auricular"].matrix_basis; cable(M@V((.086,0,-.035)),TELM@V((-.09,.09,.02)),.09)
def petrov(t,ex="tenso",mira=(0,0),yaw=0,pit=0,roll=0,manos=("mesa","mesa"),incl=9,vivo=1,resp=1,blink=True,seed=0):
    P.reset(); P.sentar(incl); P.respira(t,resp,.28+.12*(resp>1.5)); P.cabeza(yaw,pit,roll,t,vivo)
    d=.004*nz(t*2.3,20)
    for L,s,m in (("L",1,manos[0]),("R",-1,manos[1])):
        if m=="mesa": P.brazo(L,a2(P,(s*.20,-.36+d,.812)),(s*.7,.35,-.6),(-s*.45,-1,-.12),(0,0,-1)); P.dedos(L,.22+.05*nz(t*.9,30+s),.15)
        elif m=="flota":  # sobre el teléfono, temblando
            q=V((.50+.006*nz(t*8,1),-.36+.01*nz(t*.9,2),.985+.012*nz(t*7,3))); P.brazo(L,a2(P,q),(.9,.2,-.45),(.02,-1,-.30),(0,0,-1)); P.dedos(L,.18+.05*nz(t*6,4),.1)
        elif m=="agarra": P.brazo(L,a2(P,(.49,-.405+.002*nz(t*11,1),.985+.002*nz(t*12,3))),(.9,.2,-.45),(.05,-1,-.38),(0,0,-1)); P.dedos(L,.62,.5)
        elif m=="cara": P.brazo(L,a2(P,P.mundo("eye."+L)+V((s*.02,-.055,-.235))),(s*.6,.1,-1),(-s*.42,.30,1),(-s*.2,1,-.1)); P.dedos(L,.52,.25,indice=.25)
        elif isinstance(m,tuple): P.brazo(L,*m[0]); P.dedos(L,*m[1])
    P.cara(EX[ex] if isinstance(ex,str) else ex,t,mira,blink,seed)
def al_oido(t,k):
    """k 0→1: auricular de la base al oído izquierdo, mano incluida"""
    ear=P.mundo("head",(0,0,0)); H=(P.W@P.pm("head")).to_3x3(); e=P.mundo("eye.L"); jaw=P.mundo("jaw")
    up=H.col[1].normalized(); fw=(-H.col[2]).normalized() if (-H.col[2]).y<0 else H.col[2].normalized(); lat=V((1,0,0)); lat=(lat-up*lat.dot(up)-fw*lat.dot(fw)).normalized()
    c=e-fw*.045+lat*.075-up*.062
    ax=(up*.80-fw*.60).normalized(); z=(lat*1.0+fw*-.0).normalized(); z=(z-ax*z.dot(ax)).normalized(); y=z.cross(ax)
    F=Matrix((ax,y,z)).transposed().to_4x4(); F.translation=c
    q=AUR0.to_quaternion().slerp(F.to_quaternion(),ss(k,.1,1)); a=AUR0.translation; b=F.translation; pos=a.lerp(b,ss(k,0,1))+V((.05,-.03,.10))*math.sin(math.pi*ss(k,0,1))
    M=q.to_matrix().to_4x4(); M.translation=pos; O["auricular"].matrix_basis=M
    zz=(M.to_3x3()@V((0,0,1))); xx=M.to_3x3()@V((1,0,0)); g=M@V((-.005,0,.018)); 
    dd0=V((.05,-1,-.38)); dd1=(up*.42-lat*.55+fw*.35).normalized()*1; dd=dd0.normalized().lerp(dd1,ss(k,.15,1)).normalized(); pp=(-zz)
    wr=g+zz*.022-dd*.092
    P.brazo("L",a2(P,wr),(.95,.1,-.55),dd,pp); P.dedos("L",.60,.55)
def oficial(A,t,gira=0,ex="calma",mira=(0,0),seed=0,teclea=1):
    A.reset(); A.sentar(12-10*gira); A.respira(t+seed)
    for b,k in (("spine04",.12),("spine03",.14),("spine02",.16),("spine01",.18)): A.rot(b,(0,0,1),gira*85*k)
    A.cabeza(gira*52,2-3*gira,gira*3,t+seed)
    for L,s in (("L",1),("R",-1)):
        q=.006*max(0,math.sin(t*11+s+seed))*teclea
        A.brazo(L,V((s*.17+gira*.05,-.42,.80-A.rig.location.z+q+.03)),(s*.8,.3,-.5),(-s*.3,-1,-.15),(0,0,-1)); A.dedos(L,.3+.12*math.sin(t*9+s*2+seed)*teclea,.15)
    A.cara(EX[ex],t,mira,True,seed)
def fila(t,**k):
    oficial(O1,t,seed=3,**k); oficial(O2,t,seed=8,**k)
W=lambda *a:a
UNO=[17.5,18.4,19.24,20.08,20.96]
def prog(t,v=5.2): return [max(0,min(.86,(t-u)/v+.03)) if t>=u else 0 for u in UNO]
OJ=lambda:(P.mundo("eye.L")+P.mundo("eye.R"))/2
# ---------------- planos ----------------
def A1(t,u):
    alarma(t,1,prog=[.5,0,0,0,0]); petrov(t,mezcla("miedo","shock",ss(t,-.4,.12)),(4,2),yaw=-4,pit=-3+4*ss(t,0,.5),resp=2,incl=12-5*ss(t,0,.4),blink=False,manos=("mesa","mesa")); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(e.x+.12-.08*u,-.98+.16*ss(u,0,1),e.z-.10+.04*u),(e.x,e.y,e.z-.025),70+8*u,P.mundo("eye.L",(0,.02,0)),2.4,shake=.55*(1-u*.5),t=t,roll=-3+3*u)
def A2(t,u):
    alarma(t,1,prog=[.55+.1*u,0,0,0,0]); petrov(t,"shock",manos=("mesa","mesa"),resp=2); aur_mesa(); fila(t,gira=0,ex="miedo"); sillaP(True)
    cam_a(cam,(-.62+.1*u,1.55-.75*u,1.62),(.1,-6,2.05),30,(0,-8.8,2.4),4,shake=.5,t=t)
def A3(t,u):
    alarma(4.4+.0*t if False else t,1,prog=[.62,0,0,0,0]); fila(t); petrov(t); aur_mesa(); sillaP(True)
    k=ss(t,4.42,4.62); cam_a(cam,(0,-1.6-1.7*k-.3*u,2.2+.9*k),(0,-8.8,2.75+.72*k),44+2*u,None,0,shake=.35+1.3*max(0,1-abs(t-4.62)*4),t=t,roll=2-2*k)
def B2(t,u):
    alarma(t,0); petrov(t,"calma",(6,14),yaw=5,pit=16,manos=("mesa","mesa"),resp=.8,seed=2); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    cam_a(cam,(1.5-1.0*u,-2.45+.25*u,1.55-.05*u),(-.02,-.1,1.12),42,OJ(),3.2,shake=.12,t=t)
def C1(t,u):
    alarma(t,1,prog=prog(t)); petrov(t,"tenso"); aur_mesa(); fila(t,ex="miedo"); sillaP(True)
    cam_a(cam,(.45-.35*u,-.9-1.2*u,1.72+.12*u),(.05,-8.8,2.25),30,(0,-8.8,2.4),5,shake=.25,t=t)
def C2(t,u):
    alarma(t,1,prog=prog(t)); petrov(t,mezcla("tenso","miedo",ss(u,.2,.8)),(-7,-3),yaw=-6,pit=-2,resp=1.8,seed=1); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(e.x-.52+.05*u,e.y-.52-.02*u,e.z-.02),(e.x-.01,e.y,e.z-.035),62,P.mundo("eye.R",(0,.02,0)),2.2,shake=.3,t=t)
def C3(t,u):
    alarma(t,1,prog=prog(t)); petrov(t); aur_mesa(); fila(t); sillaP(True); g=max(0,1-abs(t-20.99)*5)
    cam_a(cam,(.25+.1*u,-4.5-1.1*u,2.05),(.12+.15*u,-8.8,2.45),32,None,0,shake=.3+1.4*g,t=t,roll=-2*u)
def D1(t,u):
    alarma(t,.85,prog=[.7]*5); petrov(t,"tenso",(20,14),yaw=22,pit=14,manos=("flota","mesa"),resp=1.5); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    cam_a(cam,(1.02-.12*u,-1.05+.10*u,1.09-.03*u),(.46,-.46,.89),50,(.5,-.50,.90),2.6,shake=.22,t=t)
def E1(t,u):
    alarma(t,.6,prog=[.75]*5); petrov(t); fila(t); aur_mesa(); reloj(.25+ (int((t-27.74)*2)/2)*.004+.0); c=O["reloj"].location
    cam_a(cam,(c.x+.25-.1*u,c.y-1.15+.25*u,c.z-.20),(c.x,c.y,c.z-.01),50,None,0,shake=.2,t=t,roll=4-3*u)
def E2(t,u):
    sienta(O1,-.80,-2.9); sienta(O2,.82,-2.85); [setattr(A,"W",Matrix.Translation(A.rig.location)) for A in (O1,O2)]
    alarma(t,.8,prog=[.78]*5); petrov(t,"tenso"); aur_mesa(); sillaP(True); k=ss(t,28.95,29.55); oficial(O1,t,gira=k*1.05,ex="miedo",mira=(8*k,0),seed=3,teclea=1-k); oficial(O2,t,gira=-k*1.12,ex="tenso",mira=(-8*k,0),seed=8,teclea=1-k)
    [setattr(O["lamp"+q],"hide_render",True) for q in "ABC"]; O["mon"].hide_render=True
    cam_a(cam,(.03,-.25-.30*u,1.42),(.0,-2.95,1.22),29,(0,-2.8,1.2),5,shake=.25,t=t)
def E3(t,u):
    k=ss(t,30.75,31.15); alarma(t,.85,prog=[.8]*5); petrov(t,mezcla("tenso","miedo",.6),(14,10),yaw=13,pit=9,manos=("agarra" if t>30.95 else "flota","mesa"),resp=2); aur_mesa(); fila(t,gira=0); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(.98-.10*u,-1.18+.1*u,1.03),(.24,-.20,1.09),44,vl((.5,-.42,.95),e,ss(u,.35,.65)),2.6,shake=.3,t=t)
def F1(t,u):
    alarma(t,.55,prog=[.8]*5); petrov(t,mezcla("tenso","duda",ss(t,32.2,32.8)),(lerp(8,-9,ss(t,32.3,32.7)),-4),yaw=lerp(6,-4,ss(t,32.2,33)),pit=1,roll=3*ss(t,32.3,33),resp=1,seed=4,manos=("mesa","cara")); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(e.x+.30-.12*u,e.y-.80+.12*u,e.z-.07),(e.x,e.y,e.z-.055),54,P.mundo("eye.L",(0,.02,0)),2.4,shake=.15,t=t)
def F2(t,u):
    alarma(t,1,prog=[.8]*5,muchos=ss(t,33.7,35.0)*1.1); petrov(t); aur_mesa(); fila(t,ex="miedo"); sillaP(True)
    cam_a(cam,(-.3+.2*u,-3.9-1.0*u,1.72),(.1,-8.8,2.5),33,None,0,shake=.55,t=t,roll=2*u)
def F3(t,u):
    alarma(t,.5,prog=[.82]*5); petrov(t,"duda",(0,-6),pit=-4); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    cam_a(cam,(.42-.14*u,1.30-.12*u,1.40),(.06,-8.8,2.75),33,(0,-8.8,2.4),3.2,shake=.12,t=t)
def H1(t,u):
    alarma(t,.5,prog=[.84]*5); k=ss(t,40.05,41.05); petrov(t,"decide",(lerp(14,-2,k),lerp(12,-2,k)),yaw=lerp(15,-3,k),pit=lerp(12,-2,k),roll=3*k,manos=("mesa","mesa"),incl=8,resp=1,seed=3); al_oido(t,k); fila(t); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(.62-.18*u,-1.52+.18*u,1.24),(.10,-.12,1.13),44,e,2.6,shake=.18,t=t)
def H2(t,u):
    alarma(t,.4,prog=[.86]*5); v=voz(t) if t>41.95 else 0; ex=dict(EX["habla"]); ex["mouth-open"]=.42*v; ex["mouth-parling"]=.25*v; ex["mouth-protusion"]=.25*max(0,nz(t*7,9))*v; ex["mouth-compression"]=.35*(1-v)
    petrov(t,ex,(-3,0),yaw=-6,pit=0,roll=3,incl=8,seed=6); al_oido(t,1); fila(t); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(e.x-.22+.06*u,e.y-.78+.16*u,e.z-.05),(e.x+.015,e.y,e.z-.055),52,P.mundo("eye.R",(0,.02,0)),2.4,shake=.12+.5*max(0,1-abs(t-42.3)*5),t=t)
def I1(t,u):
    k=1-ss(t,44.75,45.25); alarma(t,.5*k,prog=[.86*k]*5 if k>.02 else None); petrov(t,"miedo",(0,-6),pit=-3,incl=4); aur_mesa(); fila(t,ex="miedo",teclea=0); sillaP(True); O["mon"].hide_render=True
    cam_a(cam,(-1.15+.5*u,1.75-.25*u,1.75),(.05,-6,1.95),30,(0,-1,1.3),5,shake=.1,t=t)
def I2(t,u):
    alarma(t,0); petrov(t,mezcla("miedo","alivio",ss(t,45.75,46.25)),(0,0),pit=lerp(-3,9,ss(t,45.9,46.7)),incl=6+6*ss(t,45.9,46.7),resp=2.6,blink=False,vivo=.6); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(e.x+.24,e.y-.88+.1*u,e.z-.04),(e.x,e.y,e.z-.08),50,P.mundo("eye.L",(0,.02,0)),2.4,shake=.08,t=t)
def J1(t,u):
    alarma(t,0); petrov(t,mezcla("calma","sereno",ss(u,.2,.8)),(9,-3),yaw=13,pit=-3,incl=3,resp=1,seed=5); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    cam_a(cam,(.60-.12*u,-1.45+.14*u,1.08),(.02,-.02,1.17),46,OJ(),2.6,shake=.08,t=t)
def K1(t,u):
    alarma(t,.75,prog=[.86]*5); petrov(t,mezcla("tenso","duda",.4),(1,1),yaw=-1,pit=1,incl=10,resp=1.2,seed=0,blink=False,vivo=.6); aur_mesa(); fila(t); sillaP(True); O["mon"].hide_render=True
    e=OJ(); cam_a(cam,(e.x+.015,-1.0+.30*ss(u,0,1),e.z-.03),(e.x,e.y,e.z-.04),50,P.mundo("eye.L",(0,.02,0)),2.2,shake=.14,t=t)
PL=[(0,62,A1),(62,128,A2),(128,166,A3),(290,385,B2),(490,548,C1),(548,602,C2),(602,650,C3),(650,730,D1),(832,864,E1),(864,903,E2),(903,953,E3),(953,1008,F1),(1008,1070,F2),(1070,1130,F3),(1183,1238,H1),(1238,1295,H2),(1295,1368,I1),(1368,1408,I2),(1511,1575,J1),(1669,1761,K1)]
def pinta(f):
    for a,b,fn in PL:
        if a<=f<b:
            if fn is not E2 and O1.rig.location.x!=-1.35:
                sienta(O1,-1.35,-2.95); sienta(O2,1.55,-2.95); [setattr(A,"W",Matrix.Translation(A.rig.location)) for A in (O1,O2)]
            fn(f/30,(f-a)/max(1,b-a-1)); cuelga_cable()
            for A in (P,O1,O2): A.aplicar()
            return fn.__name__
    return None
if __name__=="__main__":
    ar=sys.argv[sys.argv.index("--")+1:]; modo=ar[0]
    if modo=="stills":
        esc=float(ar[2]) if len(ar)>2 else .5; S.render.resolution_percentage=int(esc*100); fs=[int(q) for q in ar[1].split(",")]; dst=WORK+"st/"
    else:
        # animación continua: un solo render por plano (persistent data evita recargar la escena)
        dst=ROOT+"frames/"; os.makedirs(dst,exist_ok=True); fs=[]
        rg=[tuple(map(int,q.split("-"))) for q in ar[1].split(",")]; T0=[time.time()]
        def pre(sc,dg=None): pinta(sc.frame_current)
        def post(sc,dg=None): print("OK",sc.frame_current,round(time.time()-T0[0],2),flush=True); T0[0]=time.time()
        bpy.app.handlers.frame_change_pre.append(pre); bpy.app.handlers.render_post.append(post)
        S.render.use_overwrite=False; S.render.filepath=dst+"#####"; S.render.use_file_extension=True
        if len(ar)>2: S.eevee.taa_render_samples=int(ar[2])
        for a,b in rg:
            for pa,pb,fn in PL:
                x,y=max(a,pa),min(b,pb)
                if x<y: S.frame_start=x; S.frame_end=y-1; bpy.ops.render.render(animation=True)
        fs=[]
    os.makedirs(dst,exist_ok=True)
    for f in fs:
        t0=time.time(); n=pinta(f)
        if not n: continue
        S.render.filepath=dst+f"{f:05d}.jpg"; bpy.ops.render.render(write_still=True); print("OK",f,n,round(time.time()-t0,1),flush=True)
