from pathlib import Path
import sys,os,subprocess,time
wd=Path(__file__).resolve().parent
os.chdir(wd)
sys.path.insert(0,str(wd))
from core import *
from hud import put,backdrop,leader,WHITE,LIGHT,MINT,SOFT
import imageio_ffmpeg
# Preserve the surgical geometry and vary only the depth and fibrosis of the anterior niche.
model=Path('anatomy.py').read_text(encoding='utf8')
model=model.replace('q=np.power(np.maximum(0,1.-(1.-dd)**1.49),1.73)','q=np.power(np.maximum(0,1.-(1.-dd)**1.49),1.73)*p.amplitude')
model=model.replace('marker=2. if sc else 0.','marker=1.59+.41*self.p.amplitude if sc else 0.')
(wd/'csdmodel.py').write_text(model,encoding='utf8')
from csdmodel import Phase,anatomy,profile,Womb
def getCam(t):
    x,y,h,yaw,tilt=spline([
        [0,-1.91,.87,10.72,25,8],[2.62,-1.79,.62,9.7,21,6],
        [4.8,-.66,.065,5.55,15,4.6],[7.5,-.04,.024,3.88,11,2.8],
        [8.75,.049,.04,3.42,3.5,.0],[12.5,.042,.04,3.39,3.0,.0],
        [14.05,-.022,-.11,4.56,13,3.5],[16.6,-.31,-.30,5.82,18.4,5.],
        [18.,-.33,-.3,5.90,19,5.4]],t)
    return Camera((x,y,-.055),h,yaw,tilt)
def timeline(t):
    p=Phase(0)
    p.amplitude=sm(3.92,7.01,t)
    return p
def pool(s,p,t):
    if t<12.94:return
    u=sm(12.95,14.64,t)-.54*sm(15.14,17.58,t)
    if u<.002:return
    # Smooth retained-fluid surface bounded by the inferior inner lip.
    q=seq(76)[:,None]
    b=seq(31)[None,:]
    end=1.31
    ylo=-.31
    yh=ylo+u*.409
    h=ylo+(yh-ylo)*q
    wall=Womb(s,p).base(h*.46/.376,h,1.,0.,scar=True)[...,0]
    x0=wall+.02
    x1=end+.018*np.cos(q*2.7)
    x=mix(x0,x1,b)
    y=h+.016*np.cos(b*6.28)*u*q+.009*u*np.sin(3.6*t+3*b)*q
    z=-.012+.053*np.sin(np.pi*b)*np.sin(np.pi*q)
    s.mesh(xyz(x,y,z),22)
    s.tube(xyz(x[-1,:],y[-1,:],z[-1,:]),.011*u,22,k=9)
    # A slow egress remains visible in the open cervical canal.
    for start in [14.79,15.84,16.85]:
        f=(t-start)/1.38
        if not 0<f<1:continue
        g=sm(0,.18,f)*(1-sm(.83,1.,f))
        r=.061*g
        py=-.10-.39*f-1.79*f*f
        px=1.293+.14*sm(0.,.45,f)+.146*f*f
        s.ball((px,py,.033),V(r,1.65*r,r*.85),22,k=14)
def tick(img,cam,t):
    def show(a,b):return sm(a,a+.4,t)*sm(b,b-.37,t)
    a=show(8.12,12.92)
    b=show(9.95,12.92)
    if a==0:return
    near=profile(0.)
    base=near[2]-near[3]
    x1,y=cam.loc((base-.856,0.,0.))
    x2,_=cam.loc((base,0.,0.))
    x0,_=cam.loc((near[0]+.124*ramp(.51,-1.05,0.)-.08,0.,0.))
    d=ImageDraw.Draw(img)
    def l(seg,clr,am,w=5):
        d.line(seg,fill=(3,24,37,int(174*am)),width=w+4)
        d.line(seg,fill=clr+(int(255*am),),width=w)
    def cap(x,y,c,f):
        l([(x,y-16),(x,y+16)],c,f,5)
    l([(x1,y),(mix(x1,x2,sm(8.12,8.72,t)),y)],LIGHT,a)
    cap(x1,y,WHITE,a)
    cap(x2,y,LIGHT,a)
    for z in range(19,113,16):
        for sign in [-1,1]:
            l([(x2,y+z*sign),(x2,y+(z+6)*sign)],LIGHT,a,2)
    if b:
        l([(x1-4,y),(mix(x1-4,x0,sm(9.95,10.52,t)),y)],MINT,b)
        cap(x0,y,MINT,b)
    leader(img,cam,(base-.428,0.,0.),1574,337,'凹陷深度',show(8.69,12.92),True)
    leader(img,cam,((base-.856+near[0]-.052)*.5,0.,0.),734,367,'残余肌层厚度（RMT）',show(10.48,12.92))
def labelset(t,p,c):
    hd=backdrop().copy()
    def show(a,b):return sm(a,a+.30,t)*sm(b,b-.30,t)
    def txt(pt,x,y,name,a,b,special=False):
        leader(hd,c,pt,x,y,name,show(a,b),special)
    put(hd,82,89,'女性盆腔正中矢状面',32,'m',MINT)
    put(hd,79,166,'什么是子宫切口憩室？',55,'b',WHITE)
    txt((1.92,3.02,.035),1555,278,'子宫肌层',-.5,3.45)
    txt((.958,1.9,-.11),1555,430,'子宫腔',-.5,3.94)
    txt((2.089,-1.78,.02),1555,822,'宫颈',-.5,3.94)
    txt((-2.23,-1.33,-.02),511,632,'膀胱',-.5,4.94)
    txt((.843,.018,.04),549,414,'子宫下段前壁',-.5,4.56,True)
    txt((1.205-.47*p.amplitude,.018,.035),1562,487,'切口憩室',5.22,8.05,True)
    txt((1.42,.61,-.04),1562,248,'宫腔',4.66,8.05)
    txt((.283,.021,.022),598,428,'变薄的肌层',6.13,8.05)
    tick(hd,c,t)
    txt((1.045,-.124-.052*sm(15.14,17.58,t),.011),548,392,'滞留的经血',14.1,18.6,True)
    txt((1.533,-.962,.0),1571,726,'宫颈管',14.65,18.6)
    txt((1.325,.865,-.074),1571,275,'宫腔',13.55,18.6)
    rows=[
        (-.5,3.90,'切口的位置','剖宫产切口通常位于靠近膀胱的','子宫下段前壁。'),
        (3.9,8.0,'憩室的形成','切口愈合不良时，瘢痕处可形成','与宫腔相通的凹陷。'),
        (8.,12.94,'超声如何判断？','瘢痕处凹陷深度 ≥ 2 mm，','符合切口憩室的超声定义。'),
        (12.94,18.55,'为什么经后仍有出血？','少量经血滞留在憩室内，缓慢排出时','可引起经后点滴出血。')]
    for j,(a,b,title,line1,line2) in enumerate(rows):
        aa=show(a,b)
        if aa<.001:continue
        put(hd,83,728,'%02d'%(j+1),43,'n',MINT,aa)
        d=ImageDraw.Draw(hd)
        for k in range(4):
            x=160+78*k
            d.rounded_rectangle((x,729,x+65,735),3,fill=(MINT if k==j else (72,108,125))+(int(255*aa),))
        put(hd,81,804,title,51,'b',WHITE,aa)
        put(hd,83,897,line1,36,'m',SOFT,aa)
        put(hd,83,955,line2,36,'m',SOFT,aa)
    return hd
def main():
    test=len(sys.argv)>1
    ts=[float(i) for i in sys.argv[1:]] if test else np.arange(540)/30
    w=1152 if test else 1920
    h=w*9//16
    r=Render(w,h,4)
    if not test:
        cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-s','1920x1080','-framerate','30','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-profile:v','high','-level:v','4.1','-crf','16','-threads','4','-preset','veryfast','-g','60','-movflags','+faststart',str(wd.parent/'videos'/'什么是子宫切口憩室_18秒.mp4')]
        enc=subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    store={}
    for i,t in enumerate(ts):
        p=timeline(t);c=getCam(t)
        if p.amplitude in store and t<12.94:s=store[p.amplitude]
        else:
            s=Scene();anatomy(s,p)
            if p.amplitude in (0.,1.) and t<12.94:store[p.amplitude]=s
            pool(s,p,t)
        data=r.frame(s,c,labelset(t,p,c),0.,p.burn,t)
        if test:Image.frombytes('RGB',(w,h),data).save(wd/('scene%g.jpg'%t),quality=96)
        else:
            enc.stdin.write(data)
            if not i%90: print('frames',i,flush=True)
    if not test:
        enc.stdin.close()
        assert not enc.wait()
if __name__=='__main__':main()

