from core import *
class Phase:
    def __init__(self,t):
        self.t=t
        self.fill=sm(6.04,7.92,t)*(1.-.76*sm(10.4,12.98,t)-.24*sm(32.,36.,t))
        self.split=sm(8.57,9.74,t)
        self.down=sm(9.6,12.63,t)-.69*sm(36.8,39.37,t)
        self.scope=sm(13.,15.03,t)-sm(19.63,21.09,t)
        self.lit=sm(14.92,15.69,t)-sm(16.72,17.43,t)
        self.cut=sm(17.88,20.03,t)
        self.deep=sm(24.05,26.24,t)
        self.coat=sm(29.63,31.87,t)
        self.gel=sm(34.98,36.62,t)
        self.burn=(0.,0.,0.,0.)
def camera(t):
    # Cut plane remains fixed while the camera arcs into the exposed anterior wall
    frames=[
      [0,-1.52,.85,-.06,10.7,28,9.4],
      [4.4,-1.42,.78,-.06,10.05,22,6.],
      [6.3,-1.34,.20,-.06,8.74,22,6.],
      [8.8,-1.72,-.18,-.06,6.66,24,7.2],
      [11.7,-1.39,-.36,-.06,6.34,26,6.],
      [13.3,-.52,-.78,0,7.74,19,4.],
      [14.67,-.21,-.93,0,7.48,15,3.],
      [16.13,-.21,-.06,0,5.49,21,4.],
      [18.6,-.2,.04,0,4.64,26.4,5.],
      [20.98,-.17,.0,0,4.43,28,6.4],
      [22.2,-.11,.0,0,4.38,20,5.2],
      [24.6,-.04,.0,0,4.25,13,3.5],
      [26.78,-.1,.0,0,4.16,18,4.5],
      [29.53,-.32,.0,0,4.43,31,7.8],
      [31.94,-.55,.0,-.05,4.63,42,10.6],
      [34.0,-.72,.0,-.08,5.25,46,12.],
      [36.44,-.68,.0,-.06,5.38,43,10.7],
      [39.36,-1.52,.84,-.06,10.52,25,8.],
      [40.,-1.52,.84,-.06,10.52,25,8.]]
    x,y,z,h,a,b=spline(frames,t)
    return Camera((x,y,z),h,a,b)
# Positions in centimetres, anterior to the left, superior upward.
control=np.array([
[-2.88, .99,2.44,1.71,.284,.89],
[-2.81, .826,2.58,1.704,.232,1.00],
[-2.60, .63,2.77,1.683,.166,1.13],
[-2.25, .48,2.851,1.647,.144,1.22],
[-1.63,.37,2.871,1.59,.164,1.34],
[-1.12,.366,2.797,1.542,.159,1.356],
[-.61,.34,2.742,1.489,.134,1.36],
[-.12,.268,2.773,1.442,.143,1.47],
[.42,.089,2.887,1.365,.186,1.65],
[1.12,-.368,2.956,1.195,.244,1.92],
[1.90,-1.059,3.025,.94,.262,2.42],
[2.67,-1.57,2.96,.715,.305,2.69],
[3.4,-1.68,2.738,.529,.325,2.755]],dtype='f')
profile=Cubic(control[:,0],control[:,1:],bc_type=('not-a-knot',((1),[0,-.19,-.19,0,0.])))
class Womb:
    def __init__(self,s,p):
        self.p=p;self.s=s
        self.tgrid=seq(49)[None,:]
        self.a=seq(53)[None,:]*np.pi*.5
    def base(self,w,h,v,k,side=-1,scar=False):
        p=self.p
        # v is distance through wall, w is the neutral (undeformed) height
        out,back,lumen,r,dep=np.moveaxis(profile(h),-1,0)
        cent=(out+back)*.5
        thin=.124*ramp(.51,-1.05,h)
        out+=thin;back-=thin
        co,si=np.cos(k),np.sin(k)
        if side==-1:
            out=out-(.046*p.deep+.139*p.coat)*np.exp(-(h/.7)**2)
            out-=.033*p.coat*np.exp(-((h+.16)/.27)**2)
        else:out=back
        # Internal os and mucosal folds
        r=r+(.080*p.scope)*ramp(.55,.04,h)+.010*np.sin(18*h)*ramp(.2,-.54,h)
        wi=(.37+1.235*ramp(-.28,3.5,h))
        inner=lumen+side*r*co
        ext=cent+(out-cent)*co
        zext=-dep*si
        zint=-wi*si
        if scar:
            dd=np.clip(1.-np.abs(w)/.46,0.,1.)
            q=np.power(np.maximum(0,1.-(1.-dd)**1.49),1.73)*p.amplitude
            k0=1.-ramp(.34,.97,k)
            inner-=.856*q*k0
            ext-=.08*q*k0
            zint-=.46*q*si*k0
        x=mix(ext,inner,v)
        z=mix(zext,zint,v)
        cerv=ramp(-2.55,-2.88,h)
        buff=.207*np.sin(np.pi*v)*cerv
        height=h-buff
        return xyz(x,height,z)
    def wall(self,q,v,k,part):
        p=self.p
        if part=='back':return self.base(q,q,v,k,1)
        # Two coapting lips with deep apposition and a superficial bevel.
        level=.439-.063*v+.072*np.sin(v*3.14)+.015*np.sin(3*v*np.pi)
        both=(p.deep*(.57+.43*ramp(.03,.59,v)) + .43*p.coat*(1.-ramp(.03,.59,v)))
        seam=(p.coat*(-.315+.54*ramp(.0,.43,v)-.213*ramp(.43,.93,v))
               +p.deep*.021*np.sin(v*np.pi))
        if part=='niche':
            h=(q/.46)*level
            return self.base(q,h,v,k,scar=True)
        if part=='lat':
            h=(q/.46)*level
            h=mix(h,seam+(1.-both)*h,1.-ramp(1.04,1.53,k))
            return self.base(q,h,v,k)
        sign=1 if part=='high' else -1
        edge=sign*level*(1.-both)+seam
        edge=mix(sign*level,edge,1.-ramp(1.04,1.53,k))
        h=q+(edge-sign*.46)*(1.-ramp(.46,1.91,np.abs(q)))
        g=self.base(q,h,v,k)
        d=np.abs(q)-.46
        g[...,0]+=(.022+.015*(p.deep-p.coat))*np.exp(-d/.045)*(1.-v)*np.cos(k)
        g[...,2]-=(.006+.042*p.cut+.021*p.coat)*np.exp(-d/.063)*(1.-ramp(.02,.25,k))
        return g
    def patch(self,part,q,k0=0,k1=np.pi*.5):
        s=self.s;v=self.tgrid
        k=mix(k0,k1,seq(49)[None,:])
        sc=part=='niche'
        marker=1.59+.41*self.p.amplitude if sc else 0.
        if k0==0:
            g=self.wall(q,v,0.,part)
            zg=-.044*(1.-ramp(0,.046,v))-.041*ramp(.947,1.,v)
            g[...,2]+=zg+.048*np.sin(np.pi*v)-.005*np.cos(37*v+q*1.9)
            s.mesh(g,1,(v,q,marker))
        for u,mat in [(0.,2),(1.,3)]:
            g=self.wall(q,u,k,part)
            g[...,2]-=(.043 if mat==2 else .038)
            if mat==3:g[...,0]+=.018*np.sin(q*20+k*6)*np.sin(k*2)
            s.mesh(g,mat,(u+np.sin(k)*.44,q,marker))
        if part in ('high','low'):
            w=q[0,0] if part=='high' else q[-1,0]
            grid=seq(38)[None,:]
            aa=seq(31)[:,None]*1.022
            g=self.wall(w,grid,aa,part)
            g[...,2]-=.043*(1.-ramp(.04,.19,aa))
            s.mesh(g,4,(grid,w,0.))
        if sc and self.p.cut>0.:
            grid=seq(25)[None,:];aa=seq(24)[:,None]*1.02
            g=self.wall(q[-1,0],grid,aa,part)
            s.mesh(g,4,(grid,q[-1,0],2.))
        if part=='lat':
            u=seq(30)[None,:]
            g=self.wall(q,u,k0,part)
            s.mesh(g,4,(u,q,0))
        if part in ('back','low'):
            g=self.wall(-2.88,v,k.T,part)
            s.mesh(g,2,(v,-2.88,0.))
    def fundus(self):
        # Offset domes join the sagittal slab to its lateral wall.
        a=(seq(96)[:,None]-.5)*np.pi
        def crown(a,v,k):
            c=np.cos(a)
            x=.529+np.sin(a)*(2.209-1.884*v)*np.cos(k)-c*c*(.203-.128*v)*np.cos(k)**2
            y=3.4+c*(1.795-1.233*v)*np.cos(k)
            z=-np.sin(k)*(2.755-1.15*v)
            return xyz(x,y,z)
        v=self.tgrid
        g=crown(a,v,0.)
        g[...,2]+=-.044*(1.-ramp(0,.046,v))-.041*ramp(.947,1.,v)+.048*np.sin(np.pi*v)-.005*np.cos(37*v+3.4*1.9)
        self.s.mesh(g,1,(v,3.4+np.pi*.5+a,0))
        for u,mat in [(0.,2),(1.,3)]:
            g=crown(a,u,self.a)
            g[...,2]-=.043 if mat==2 else .038
            self.s.mesh(g,mat,(u+np.sin(self.a)*.44,3.4+np.pi*.5+a,0))
    def vessels(self):
        s=self.s
        for j,(lo,hi,k,d) in enumerate([(.65,3.2,1.12,-.18),(1.75,2.37,1.05,-.46),(2.65,3.39,1.,.32),(.9,1.74,1.03,.33),(1.65,2.67,1.03,-.16),(-2.4,-.59,.92,.3),(-1.79,-.82,1.09,-.29)]):
            t=seq(61)
            q=mix(lo,hi,t);angle=k+d*t+(.023*np.sin(19*t+j)+.017*np.sin(32*t+j))*np.sin(t*np.pi)
            points=self.wall(q,0.,angle,'high' if lo>0 else 'low')
            points[:,2]-=.051;points[:,0]-=.004
            s.tube(points,(.019 if j in (0,5) else .011)*(.12+.88*np.abs(np.sin(np.pi*t))**.55),20,k=7)
    def build(self):
        self.patch('high',np.linspace(.46,3.4,111)[:,None])
        self.patch('low',np.linspace(-2.88,-.46,92)[:,None])
        self.patch('back',np.linspace(-2.88,3.4,183)[:,None])
        self.patch('lat',np.linspace(-.46,.46,43)[:,None],1.02)
        if self.p.cut<.9999:
            self.patch('niche',np.linspace(-.46,.46-.92*self.p.cut,65)[:,None],0.,1.02)
        self.fundus();self.vessels()
        if self.p.gel>.001:
            a=seq(52)[:,None];b=seq(38)[None,:];k=.025+(.9-.1*np.cos(a*6.28))*b
            h=(.61-1.19*a*self.p.gel)*(.8+.2*np.sin(b*3.14))
            g=self.base(h,h,0,k)
            g[...,0]-=.144*(.43+.57*np.sin(a*np.pi)*np.sin(b*np.pi))
            g[...,2]-=.059
            self.s.mesh(g,18,(a,b,0))
def vaginal(s):
    # Open fornices and oblique vaginal canal
    y=seq(83)[:,None];v=seq(13)[None,:]
    s.mesh(xyz(1.19+.97*v,-1.97-3.9*y,-1.403),9,(.26+.09*np.cos(y*75),y,0))
    for side in (-1,1):
        q=along([[.54,-1.89],[.266,-2.23],[.256,-2.88],[.52,-3.56],[.94,-4.57],[1.14,-5.85]] if side==-1 else [[2.805,-1.55],[3.151,-2.22],[3.046,-3.02],[2.652,-3.82],[2.38,-4.81],[2.21,-5.85]],y)
        g=xyz(q[...,0]+side*(v*(.15+.09*y)-.042*np.cos(71*y)*(1.-v)),q[...,1],-.12+.035*np.sin(v*np.pi))
        s.mesh(g,9,(v,y,0.))
        k=seq(26)[None,:]*1.5707963
        g=xyz(mix(1.59,q[...,0],np.cos(k))-side*.037*np.cos(71*y)+side*.013,q[...,1],-.108-np.sin(k)*1.19)
        s.mesh(g,9,(.25+.10*np.cos(y*75),y,0))
def bform(p):
    f=p.fill;d=p.down
    return (-2.23-.136*f-.40*d,-1.40+.112*f-1.14*d,1.835+.300*f-.043*d,1.625+.382*f-.146*d)
def bladder(s,p):
    cx,cy,rx,ry=bform(p)
    # Outer shape, cut wall, internal fluid meniscus
    def shell(a,v,k):
        m=np.cos(a);n=np.sin(a)
        tx=.07*m-.045*m*m-.155*ramp(-.68,-1.,m)
        r=(rx-.191*v)*(1.+.196*m+.078*m*m)
        X=cx+r*n*np.cos(k)+tx
        Y=cy+(ry-.197*v)*m+.083*n-.228*ramp(-.72,-1.,m)
        Z=-r*n*np.sin(k)*.99
        return xyz(X,Y,Z)
    a=np.pi*seq(161)[:,None];k=np.pi*seq(87)[None,:]
    g=shell(a,0,k);g[...,2]-=.033
    s.mesh(g,6,(a,k,0))
    for k0 in (0,np.pi):
        v=seq(16)[None,:]
        g=shell(a,v,k0)
        g[...,2]+=.031*np.sin(np.pi*v)-.033
        s.mesh(g,5,(v,a,0))
    h=seq(87)[None,:]
    g=shell(a,1,np.arccos(1.-2*h))
    g[...,2]=-.029-.48*(4*h*(1-h))*np.sin(a)
    g[...,0]=cx+(g[...,0]-cx)*1.005
    s.mesh(g,7,((1.-np.cos(a))*.5,a,0))
    # Neck, urethra and catheter
    q=along([[cx-.09,cy-ry+.035,-.225],[cx-.32,cy-ry-.35,-.23],[cx-.63,cy-ry-1.3,-.25],[cx-.86,cy-ry-2.4,-.3]],seq(55))
    s.tube(q,.182-.066*ramp(0,.3,seq(55)),6,k=20)
    if p.t>=5.48 and p.t<13.16:
        b=sm(5.48,6.26,p.t)-sm(12.18,13.16,p.t)
        path=along([[cx-.11,cy-ry+.35,.055],[cx-.22,cy-ry-.165,.04],[cx-.52,cy-ry-1.01,-.03],[cx-1,cy-ry-3.,-.08]],seq(42))
        path[:,1]-=(1.-b)*2.6
        s.tube(path,.056,12,k=12)
        s.ball(path[0],.057,12,9)
        if p.t<7.88:
            for i in range(6):
                a=(p.t*1.3+i/6)%1.
                j=path[0]+V(.18*a+.045*sin(i),.76*a,.02)
                s.ball(j,.043*(1.-a)*b+.002,17,7)
def flap(s,p):
    cx,cy,rx,ry=bform(p);e=p.split;d=p.down
    # Peritoneal reflection splits along a transverse line and retracts with bladder
    a=seq(62)[:,None];k=seq(34)[None,:]
    end=V(cx+rx*.865,cy+ry*.688,.048)
    low=V(cx-.75,cy+ry-.042,-.068)
    touch=V(-.524-.066*p.fill,.307+.317*p.fill,-.071)
    target=mix(touch,end,e)
    q=along([low,[cx+.18,cy+ry+.035,-.076],[cx+1.10,cy+ry*.92+.068,-.068],target],a)
    rest=mix(touch,V(-.284,1.045,-.09),e)
    u=along([rest,mix(rest,V(-.387,1.09,-.11),.46)+V(.061*(1.-e),-.033,0),[-.452,1.254,-.105],[-.686,1.568,-.095]],a)
    for path in [q,u]:
        g=xyz(path[...,0]+.351*k*k+.026*np.sin(18*k+6*a)*k,path[...,1]-.226*k*k+.034*np.sin(17*k+5*a)*k,path[...,2]-1.137*k)
        s.mesh(g,8,(a,k,0))
        s.tube(path[:,0,:],.033,8,k=12)
    return touch,end
def anatomy(s,p):
    Womb(s,p).build();vaginal(s);bladder(s,p);flap(s,p)

