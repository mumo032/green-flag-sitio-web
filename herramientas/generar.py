import sys,os; sys.path.insert(0,'/tmp/3d'); import esc,time
Q=sys.argv[1]; D='/tmp/3d/out/'
if Q=='seq':
    for i in range(40):
        t=i/39; esc.clear(); esc.grupo(lambda:esc.monstera(.06+.94*t),(0,0,0),1,-.55*(1-t)); esc.studio(); esc.out(D+f's{i:02d}.png',720,860,32); print('S',i,flush=True)
else:
    k=1 if Q=='fin' else .4
    for n,p in(('poca','suegra'),('media','calathea'),('mucha','monstera')):
        for a,(w,h) in((1,(1600,910)),(0,(860,1500))):
            esc.clear(); getattr(esc,p)(1); esc.cuarto(n); esc.vista(a); esc.out(D+f'{Q}_{n}_{a}.png',int(w*k),int(h*k),40 if k==1 else 20,False)
    esc.clear(); esc.familia(); esc.out(D+f'{Q}_familia.png',int(1600*k),int(1000*k),40 if k==1 else 20,False)
