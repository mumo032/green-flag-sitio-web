import sys; sys.path.insert(0,'/tmp/3d'); import esc
k,s,tag=(.4,16,'t') if sys.argv[1]=='t' else (1,40,'f')
for m,p in(('noche','suegra'),('tarde','calathea'),('dia','monstera')):
    esc.clear(); getattr(esc,p)(1); esc.momento(m); esc.out(f'/tmp/3d/out/{tag}_{m}.png',int(840*k),int(1050*k),s,False)
