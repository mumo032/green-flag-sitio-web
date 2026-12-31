import math,random,io,numpy as np,cairosvg
from PIL import Image,ImageFilter
N=1024
def ras(b,vb): 
    im=Image.open(io.BytesIO(cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" preserveAspectRatio="none"><rect x="-999" y="-999" width="2999" height="2999" fill="#000"/>{b}</svg>'.encode(),output_width=N,output_height=N))).convert('L')
    return np.asarray(im,float)/255
def blur(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),float)/255
rng=np.random.default_rng(3)
def noise(s): 
    a=Image.fromarray((rng.random((s,s))*255).astype('uint8')).resize((N,N),Image.BICUBIC); return np.asarray(a,float)/255-.5
def lin(c): return np.array([int(c[i:i+2],16)/255 for i in(1,3,5)])
def mix(a,b,t): t=t[...,None]; return a*(1-t)+b*t
def save(n,col,al,h):
    Image.fromarray((np.clip(np.dstack([col,al]),0,1)*255).astype('uint8'),'RGBA').save(f'tex/{n}.png')
    Image.fromarray((np.clip(h,0,1)*255).astype('uint8')).save(f'tex/{n}_h.png')
def monstera(seed,n,c1,c2):
    r=random.Random(seed)
    out='M0 0C16 32 70 44 96 8C128 -40 88 -126 0 -192C-88 -126 -128 -40 -96 8C-70 44 -16 32 0 0Z'
    cuts=v=m=''
    for s in(1,-1):
        for i in range(6):
            y=-6-i*25+r.uniform(-3,3); a=math.radians(-20+i*13+r.uniform(-3,3)); dx,dy=math.cos(a)*s,-math.sin(a); nx,ny=-dy,dx
            P=lambda t,w:f'{dx*t+nx*w:.1f} {y+dy*t+ny*w-t*t*.0009*1:.1f}'
            st=[46,40,36,33,32,40][i]+r.uniform(-5,5); w=[4.5,5.5,6,5.5,4.5,2.5][i]*r.uniform(.8,1.15)
            if i<6: cuts+=f'<path d="M{P(st,0)}C{P(st+1,w)} {P(st+18,w*1.15)} {P(st+34,w*.75)}L{P(160,w*1.5)}L{P(160,-w*1.2)}L{P(st+34,-w*.7)}C{P(st+18,-w*1.05)} {P(st+1,-w)} {P(st,0)}Z"/>'
            if i in(1,2,3): cuts+=f'<ellipse cx="0" cy="0" rx="{r.uniform(6,8):.1f}" ry="{r.uniform(2,3):.1f}" transform="translate({dx*17:.1f} {y-9+dy*17:.1f}) rotate({math.degrees(math.atan2(dy,dx)):.0f})"/>'
            yy=y-12.5; L=105
            v+=f'M0 {yy+6:.1f}Q{dx*35:.1f} {yy+dy*30:.1f} {dx*L:.1f} {yy+dy*L-9:.1f}'
            for k in range(4):
                t=24+k*18; m+=f'M{dx*t:.1f} {yy+dy*t:.1f}l{dx*15+nx*11:.1f} {dy*15+ny*11:.1f}M{dx*t:.1f} {yy+dy*t:.1f}l{dx*15-nx*11:.1f} {dy*15-ny*11:.1f}'
    vb='-130 -200 260 250'
    al=ras(f'<path d="{out}" fill="#fff"/><g fill="#000">{cuts}</g>',vb)
    mid=ras('<path d="M0 6V-188" stroke="#fff" stroke-width="3.4"/>',vb); ve=ras(f'<path d="{v}" fill="none" stroke="#fff" stroke-width="1.5"/>',vb); mi=ras(f'<path d="{m}" fill="none" stroke="#fff" stroke-width=".6"/>',vb)
    A,B=lin(c1),lin(c2)
    t=np.clip(.45+noise(6)*.8+noise(30)*.25+noise(200)*.12+blur(ve,14)*1.6,0,1); col=mix(A,B,t)
    col=mix(col,lin('#9DBE7C'),np.clip(blur(ve,1.2)*.55+blur(mi,1)*.12+blur(mid,1.5)*.9,0,1))
    edge=al-blur(al,5); col=mix(col,B*1.15,np.clip(edge,0,1)*.6)
    save(n,col,al,.75-blur(ve,7)*1.1-blur(mid,8)*.7-blur(mi,3)*.35+noise(60)*.05)
monstera(1,'m1','#123A22','#2B6B38'); monstera(2,'m2','#17452A','#3A7F42'); monstera(5,'m3','#3C7E3A','#79AE52')
def cal(n,seed):
    r=random.Random(seed); vb='-90 -255 180 262'
    out='M0 0C50 -12 84 -66 80 -124C76 -186 34 -226 0 -248C-34 -226 -76 -186 -80 -124C-84 -66 -50 -12 0 0Z'
    s=v=''
    for k in(1,-1):
        for i in range(11):
            y=-10-i*20+r.uniform(-1.5,1.5); w=8.6-i*.3+r.uniform(-1,1)
            s+=f'M0 {y:.1f}C{k*28} {y-6:.1f} {k*58} {y-22:.1f} {k*90} {y-56:.1f}L{k*90} {y-56-w*.5:.1f}C{k*58} {y-24-w*1.2:.1f} {k*28} {y-7-w*1.2:.1f} 0 {y-w*.6:.1f}Z'
            for q in range(5): v+=f'M0 {y-q*4:.1f}C{k*28} {y-6-q*4:.1f} {k*58} {y-22-q*4:.1f} {k*90} {y-56-q*4:.1f}'
    al=ras(f'<path d="{out}" fill="#fff"/>',vb); st=blur(ras(f'<path d="{s}" fill="#fff"/>',vb),3); mid=ras('<path d="M0 4V-244" stroke="#fff" stroke-width="2.6"/>',vb); ve=ras(f'<path d="{v}" fill="none" stroke="#fff" stroke-width=".7"/>',vb)
    dark=mix(lin('#1D4B2B'),lin('#2F6A3B'),np.clip(.5+noise(8)+noise(120)*.2,0,1)); light=mix(lin('#7FA87C'),lin('#A9C49A'),np.clip(.5+noise(10)+noise(150)*.25,0,1))
    col=mix(light,dark,np.clip(st*1.05+noise(90)*.12,0,1)); rim=np.clip(1-blur(al,16)*1.25+.25,0,1)*al; col=mix(col,lin('#1D4B2B'),np.clip(rim*2.2-.55,0,.9)); col=mix(col,lin('#BCD08F'),blur(mid,1.2)); col*= (1-blur(ve,1)*.10)[...,None]
    save(n,col,al,.7-blur(mid,8)*.8-blur(ve,3)*.35)
cal('c1',1)
def sue(n,seed):
    y,x=np.mgrid[0:N,0:N]/N; v=1-y; u=(x-.5)*2
    w=(.60+.40*np.sin(np.clip(v*1.35,0,1)*np.pi*.62))*np.where(v<.55,1,np.clip(1-((v-.55)/.45)**2.3,0,1)); w+=noise(14)*.03
    al=np.clip((w-np.abs(u))*70,0,1); ed=np.clip((np.abs(u)-w*.80)*26,0,1)
    z=v*34+noise(9)*1.1+noise(40)*.6+np.abs(u)*.3+noise(120)*.2; b=np.clip(np.sin(z*2*np.pi*.62)*1.6+noise(60)*1.5,0,1)
    col=mix(lin('#2A5236'),lin('#7F9F7C'),b*.8); col=mix(col,lin('#1C3B28'),np.clip(noise(200)*1.2,0,.35)); col=mix(col,lin('#D3C66B'),ed)
    save(n,col,al,.6+noise(200)[...]*.05*np.ones_like(u)+np.sin(u*40)*.015)
sue('s1',1)
