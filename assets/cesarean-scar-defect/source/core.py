import numpy as np
from math import sin, cos, sqrt, pi, radians, atan2, exp
import moderngl as gl, os,sys
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from scipy.interpolate import CubicSpline as Cubic, PchipInterpolator as Pchip
from scipy.ndimage import gaussian_filter
V=lambda *a:np.array(a,dtype='f')
F=lambda a:np.asarray(a,dtype='f')
def seq(n): return np.linspace(0,1,n,dtype='f')
def mix(a,b,t):return a+(b-a)*t
def clip(x):return min(max(x,0.),1.)
def sm(a,b,x):
    u=clip((x-a)/(b-a))
    return u*u*(3-2*u)
def ramp(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def xyz(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1).astype('f')
def unit(v):return v/np.maximum(np.sqrt((v*v).sum(axis=-1,keepdims=True)),1.e-8)
def along(points,t):
    return Cubic(np.linspace(0,1,len(points)),points)(t).astype('f')
def spline(rows,s):return Pchip([r[0] for r in rows],[r[1:] for r in rows])(s).astype('f')
def coord(a):return np.asarray(a,dtype='f')[...,None]
def make_noise():
    if os.path.exists('skin.npy'):return np.load('skin.npy')
    rng=np.random.default_rng(92)
    def tile(k,l):
        t=gaussian_filter(rng.standard_normal((1024,1024)).astype('f'),(k,l),mode='wrap')
        return t/t.std()
    out=np.stack([tile(1.2,1.2)*.66+tile(5,5)*.59+tile(22,22)*.55,
            tile(33,1.6)*.69+tile(17,.64)*.43+tile(68,5)*.42,
            tile(46,46)*.8+tile(15,15)*.34+tile(3,3)*.11,
            tile(.56,.56)],axis=2)
    res=np.clip(127+out*46,0,255).astype('u1')
    np.save('skin.npy',res)
    return res
@lru_cache(None)
def indices(n,m):
    q=np.arange(n*m,dtype='i4').reshape(n,m)[:-1,:-1].reshape(-1,1)
    return (q+np.array([0,m,1,1,m,m+1],'i4')).ravel()
@lru_cache(None)
def circle(k):
    a=seq(k+1)*np.pi*2
    return np.cos(a)[None,:,None],np.sin(a)[None,:,None]
class Scene:
    def __init__(self):
        self.buf=[];self.ibuf=[];self.ct=0
    def mesh(self,p,mat,attr=(0,0,0),normal=None):
        n,m=p.shape[:2]
        b=np.empty((n,m,10),dtype='f')
        b[:,:,:3]=p
        if normal is None:
            d0=np.empty_like(p);d1=np.empty_like(p)
            d0[1:-1]=p[2:]-p[:-2]
            d0[0]=p[1]-p[0];d0[-1]=p[-1]-p[-2]
            d1[:,1:-1]=p[:,2:]-p[:,:-2]
            d1[:,0]=p[:,1]-p[:,0];d1[:,-1]=p[:,-1]-p[:,-2]
            normal=np.cross(d0,d1)
        b[:,:,3:6]=unit(normal)
        for j,cc in enumerate(attr):b[:,:,6+j]=cc
        b[:,:,9]=mat
        self.buf.append(b.reshape(-1,10));self.ibuf.append(indices(n,m)+self.ct)
        self.ct+=n*m
    def tube(self,path,rad,mat=10,k=12,attr=(0,0,0),ref=None):
        p=F(path)
        d=np.empty_like(p);d[1:-1]=p[2:]-p[:-2];d[0]=p[1]-p[0];d[-1]=p[-1]-p[-2]
        d=unit(d)
        if ref is None:ref=V(0,0,1) if abs(d[:,2]).max()<.985 else V(0,1,0)
        ax=unit(np.cross(d,ref));ay=np.cross(ax,d)
        c,s=circle(k)
        no=c*ax[:,None,:]+s*ay[:,None,:]
        r=np.asarray(rad,dtype='f')
        pts=p[:,None,:]+(r[:,None,None] if r.ndim else r)*no
        self.mesh(pts,mat,attr,no if r.ndim==0 else None)
    def rod(self,a,b,r,mat=10,k=28,attr=(0,0,0)):
        a,b=F(a),F(b);d=b-a
        e=min(.21,r*.095/(np.linalg.norm(d)+.00001))
        t=V(0,0,e*.26,e,1-e,1-.26*e,1,1)
        self.tube(a+t[:,None]*d,V(.001,.91,.98,1,1,.98,.91,.001)*r,mat,k,attr)
    def ball(self,p,r,mat,k=16,attr=(0,0,0)):
        a=np.pi*seq(k)[:,None];b=2*np.pi*seq(k*2)[None,:]
        no=xyz(np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a))
        self.mesh(F(p)+no*r,mat,attr,no/r)
class Camera:
    def __init__(self,focus,span,yaw=20,elev=6):
        self.focus=F(focus);self.span=span
        a,b=radians(yaw),radians(elev)
        self.r=V(cos(a),0,sin(a));self.u=V(sin(a)*sin(b),cos(b),-cos(a)*sin(b))
        self.f=V(-sin(a)*cos(b),sin(b),cos(a)*cos(b))
    def loc(self,p):
        d=F(p)-self.focus
        return (960+1080/self.span*float(d@self.r),540-1080/self.span*float(d@self.u))
class Render:
    def __init__(self,w=1920,h=1080,aa=2):
        self.w=w;self.h=h
        self.ctx=c=gl.create_standalone_context()
        print(c.info['GL_RENDERER'],flush=True)
        self.prog=p=c.program(vertex_shader=open('mesh.vert').read(),fragment_shader=open('mesh.frag').read())
        self.post=q=c.program(vertex_shader=open('quad.vert').read(),fragment_shader=open('post.frag').read())
        self.va=c.buffer(reserve=1048576*22,dynamic=True)
        self.ib=c.buffer(reserve=1048576*12,dynamic=True)
        self.obj=c.vertex_array(p,[(self.va,'3f 3f 3f 1f','p','n','uv','mode')],self.ib)
        self.screen=c.vertex_array(q,[])
        self.noise=c.texture((1024,1024),4,make_noise().tobytes());self.noise.build_mipmaps()
        self.noise.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.color=c.texture((w,h),4);self.depth=c.depth_texture((w,h));self.depth.compare_func=''
        self.depth.filter=(gl.NEAREST,gl.NEAREST)
        self.rb=c.framebuffer([self.color],self.depth)
        self.ms=c.framebuffer([c.renderbuffer((w,h),4,samples=aa)],c.depth_renderbuffer((w,h),samples=aa)) if aa else self.rb
        self.out=c.simple_framebuffer((w,h),components=4)
        self.hud=c.texture((1920,1080),4)
        q['rgb']=0;q['dep']=1;q['txt']=2
        p['tex']=3
    def frame(self,s,cam,hud,lit=0,burn=(0,0,0,0),clock=0):
        c=self.ctx;p=self.prog;q=self.post
        v=np.concatenate(s.buf);ix=np.concatenate(s.ibuf)
        self.va.write(v);self.ib.write(ix)
        self.ms.use();self.ms.clear(0,0,0,0,depth=1)
        self.noise.use(3)
        for k,f in [('camR',cam.r),('camU',cam.u),('camF',cam.f),('center',cam.focus),('span',cam.span),('lit',lit),('burn',burn)]:
            p[k].value=f
        c.enable_only(gl.DEPTH_TEST)
        self.obj.render(vertices=len(ix))
        if self.ms!=self.rb:c.copy_framebuffer(self.rb,self.ms)
        self.out.use();c.enable_only(gl.NOTHING)
        self.color.use(0);self.depth.use(1);self.hud.write(hud.tobytes());self.hud.use(2)
        q['lit']=lit
        q['spot']=tuple(np.array(cam.loc([.22,-.01,.02]))/[1920,1080])
        q['span']=cam.span
        self.screen.render(vertices=3)
        return self.out.read(components=3,alignment=1)

