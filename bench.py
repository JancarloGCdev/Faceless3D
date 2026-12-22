# blender -b --python bench.py -- EEVEE|CYCLES [muestras] [cuadros]
import sys,os,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
ar=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["EEVEE"]
P=os.path.join(D,"planos_bunker.py"); __file__=P
exec(open(P,encoding="utf8").read().split('if __name__=="__main__":')[0])
S.render.resolution_x=720; S.render.resolution_y=1280; S.render.resolution_percentage=100
n=int(ar[1]) if len(ar)>1 else 16
if ar[0]=="CYCLES":
    S.render.engine="CYCLES"; S.cycles.device="CPU"; S.cycles.samples=n; S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"; S.render.use_persistent_data=True
else: S.eevee.taa_render_samples=n
os.makedirs(D+"/out",exist_ok=True)
for f in [int(q) for q in (ar[2] if len(ar)>2 else "40,41,42,995").split(",")]:
    t=time.time(); pinta(f); S.render.filepath=f"{D}/out/{ar[0]}_{f:05d}.jpg"; bpy.ops.render.render(write_still=True); print("BENCH",ar[0],n,f,round(time.time()-t,1),flush=True)
