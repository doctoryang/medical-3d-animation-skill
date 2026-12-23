from anatomy import *
def basis(ang,twist=-.08):
    a=radians(ang)
    v=unit(V(-cos(a),sin(a),twist))
    side=unit(np.cross(v,V(0,0,1)))
    front=np.cross(side,v)
    return v,side,front
def shaft(s,tip,d,r,start,coat=10,end=11):
    def seg(a,b,rr,m):s.rod(tip+a*d,tip+b*d,rr*r,m,24)
    seg(start,start+.23,1.,10)
    seg(start+.215,start+.258,.97,11)
    seg(start+.255,end,1.,coat)
    seg(start+.287,start+.327,1.018,12 if coat==10 else 10)
    seg(start+.37,start+.395,1.01,11 if coat==10 else 12)
    seg(start+1.35,start+1.372,1.012,11)
def scope(s,tip,d,side,fr,r,uterine=False):
    # Bevelled distal objective and twin fibre bundles
    shaft(s,tip,d,r,.23,10)
    s.rod(tip+d*.023,tip+d*.242,r*.982,10,32)
    s.rod(tip+d*.065,tip+d*.116,r*1.01,11,32)
    e=unit(-d+fr*.48+side*.19)
    o=tip+.019*e
    s.rod(tip+.066*d,o,r*.991,10,32)
    s.rod(o,o+.013*e,r*.866,11,32)
    s.rod(o+.014*e,o+.027*e,r*.56,14,32)
    s.rod(o+.027*e,o+.031*e,r*.383,12,32)
    for j in [-1,1]:
        pos=o+.016*e+unit(np.cross(fr,e))*r*.673*j
        s.ball(pos,r*.177,19,10)
    if uterine:
        s.rod(tip+.6*d,tip+3.82*d,r*1.05,10)
        for i in range(6):
            s.rod(tip+(1.+i*.5)*d,tip+(1.025+i*.5)*d,r*1.064,11)
def jaw(s,pts,d,side,front,w,thick,mat):
    # Rounded rectangular cross section
    a=(2*np.pi*seq(17))[None,:,None]
    b=np.sin(a);c=np.cos(a)
    g=pts[:,None,:]+front*np.sign(b)*np.abs(b)**.54*coord(thick)[:,None,:]+side*np.sign(c)*np.abs(c)**.48*coord(w)[:,None,:]
    s.mesh(g,mat)
def clamp(s,tip,angle,spread,type='holder',twist=-.09):
    d,n,fr=basis(angle,twist)
    scissors=type=='scissors'
    holder=type=='holder'
    l=.81 if scissors else .45 if holder else .75
    rr=.116 if holder else .122
    a=tip+l*d
    shaft(s,tip,d,rr,l+.141,10)
    s.rod(a-.082*d,a+.233*d,rr*.94,11,20)
    s.rod(a-.119*d,a+.151*d,rr*.88,10,20)
    for sign in (-1,1):
        u=V(0,.062,.145,.245,.41,.55,.76,.93,.976,1.)
        off=(.020 if scissors else .05)+spread*(1.-u)
        if scissors:off-=.053*(1.-u)**2
        pts=tip+d*coord(l*u)+n*coord(sign*off)+fr*(.041*sign if scissors else .0)
        width=(.049 if holder else .045)*(.82+.35*u)
        if scissors:width*=.23+.88*u
        thick=(.035 if scissors else .065)*np.ones_like(u)
        width[0]=.002;thick[0]=.002
        jaw(s,pts,d,n,fr,width,thick,10)
        if not scissors:
            for j in range(5):
                v=.115+j*.14
                pt=tip+d*l*v+n*(sign*(spread*(1-v)+.013))
                s.rod(pt-.045*fr,pt+.045*fr,.010,11,k=7)
        else:
            s.tube(pts[1:]-n*coord(width[1:]-.005)*sign+fr*.025,.009,10,7)
    s.rod(a-.126*fr,a+.126*fr,.072,11,k=24)
    s.rod(a+.125*fr,a+.138*fr,.051,10,k=22)
    s.rod(a+.138*fr,a+.142*fr,.019,11,k=16)
def expose(s,p):
    t=p.t
    if 6.08<t<13.25:
        b=sm(6.08,7.6,t)-sm(12.17,13.25,t)
        d,n,fr=basis(31,-.33)
        pt=V(-2.11+.143*sin(2.1*t),1.726-.24*p.down,-.127)+(1.-b)*d*8.6
        scope(s,pt,d,n,fr,.205)
        p.lap=pt
    if 7.21<t<10.64:
        u=sm(7.21,8.61,t)-sm(9.87,10.64,t)
        r=sm(8.49,10.55,t)
        a=56-7.3*r
        d,n,fr=basis(a)
        pt=V(-.566+.081*r,.654-.664*r-.25*p.down,.016-.36*p.split)+d*7.1*(1.-u)
        clamp(s,pt,a,.012+.119*(.5+.5*cos((t-8.53)*8.4)),'scissors')
        p.scissors=pt
    if 10.13<t<13.13:
        u=sm(10.13,10.94,t)-sm(12.18,13.13,t)
        d,n,fr=basis(45)
        cx,cy,rx,ry=bform(p)
        pt=V(cx+rx*.87,cy+ry*.691,.016)+d*6.51*(1.-u)
        clamp(s,pt,45,.031+.125*(1.-u),'grip')
        p.grip=pt
def hystero(s,p):
    if p.scope<.01:return
    y=-5.35+5.298*p.scope
    pt=V(1.432-.096*y,y,-.022)
    d=unit(V(.096,-1.,.0001));n=V(-.996,-.096,0);fr=V(0,0,1)
    scope(s,pt,d,n,fr,.144,True)
    p.hyst=pt
    if p.lit>.02:s.ball(pt+V(-.074,.052,.031),.054+.033*p.lit,19)
def excision(s,p):
    t=p.t
    if not 16.67<t<21.04:return
    u=sm(16.67,17.98,t)-sm(19.91,21.04,t)
    h=.439-.878*p.cut
    a=39.+10*p.cut;d,n,fr=basis(a,.044)
    pt=V(.12+.175*p.cut-.114*sin(p.cut*np.pi)+.094*sin(p.cut*3*np.pi),h,.071-.128*sin(p.cut*2*np.pi))+(1.-u)*d*6.77
    root=pt+d*.46+n*.148
    shaft(s,root,d,.108,.017,11)
    s.rod(root-.057*d,root+.058*d,.101,11)
    s.rod(root-.061*d,root-.041*d,.071,12)
    hook=along([root,root-d*.201,root-d*.404-n*.014,root-d*.499-n*.091,pt,pt+.085*d-.021*n],seq(32))
    s.tube(hook,.027,10,14)
    b=sm(17.8,18.04,t)-sm(19.88,20.09,t)
    if b>0:
        s.ball(pt,.042*b,19,11)
        p.burn=tuple(pt)+((.85+.13*cos(19*t))*b,)
    p.hook=root
def orbit(c,r,theta):
    w=np.deg2rad(theta)
    return c+r*xyz(np.cos(w),np.sin(w),np.zeros_like(w))
def knot(s,pos,col,scale=1.):
    a=np.linspace(0,2*np.pi,23)
    for sign in (-1,1):
        path=pos+scale*xyz(.044*np.sin(a),.036*sign*np.cos(a),.035*np.cos(a))
        s.tube(path,.014,col,8)
        path=pos+scale*xyz(-seq(7)*.09,sign*seq(7)*.069,.015*seq(7))
        s.tube(path,.013,col,8)
def stitch(s,p,layer):
    t=p.t
    a=t-(21.0 if layer==1 else 26.50)
    if a<=.005:return
    first=layer==1
    col=15 if first else 16
    cinch=p.deep if first else p.coat
    # Regrasp of the needle once the tip emerges through the opposite edge.
    c=V(.129,.008,.115) if first else V(-.031,-.068,.146)
    r=.754 if first else .523
    drive=sm(.82,2.24,a)
    regrasp=sm(2.23,2.91,a)
    pull=sm(2.88,4.22,a)
    leave=sm(4.02,5.25,a)
    approach=1.-sm(.0,1.17,a)
    if a<5.32:
        cen=c+V(-5.6,3.56,0)*approach+V(-5.65,2.67,0)*leave
        tip=58.-158.*drive-173.*pull
        tail=tip+189
        u=seq(68)
        needle=orbit(cen,r,mix(tail,tip,u))
        s.tube(needle,.024*(1.-.993*ramp(.753,1.,u)),10,14)
        grab1=orbit(cen,r,tail-9)
        grab2=orbit(cen,r,tip+9)
        grasp=mix(grab1,grab2,regrasp)+V(-.87,.0,.08)*sin(regrasp*pi)
        ag=33.+12.*regrasp-8.*pull
        clamp(s,grasp-.034*basis(ag)[0]+V(0.,0.,.046),ag,.014+.087*sin(regrasp*pi),'holder',.111)
        p.holder=grasp
        free=needle[0]
        if a<=3.00:
            k=sm(.79,1.84,a)
            end=V(-7.3,1.8,.13)
            path=along([free,free+V(-.61,.34-.77*(1-k),.01),free+V(-1.44,-.42*(1.-k),-.07),end],seq(50))
            s.tube(path,.014,col,9)
    if a>3.00:
        u=seq(72)
        k=sm(3.,4.13,a)
        h=89.-173.*pull
        start=orbit(c,r,89.)
        anchor=V(.655,.023,.082) if first else V(.057,-.162,.088)
        anchor[2]-=.235*sm(36.82,38.67,t)
        curve=orbit(c,r,mix(89,h,u))
        if first:
            seam=anchor+along([[0,0,0],[-.046,.318,.002],[.168,.32,.005],[.311,.017,.001],[.243,-.313,.0],[-.013,-.332,.0],[0.,0.,0.]],u)
        else:
            seam=anchor+along([[0,0,0],[-.026,.397,.002],[.165,.586,.011],[.34,.327,.013],[.29,-.162,.015],[.095,-.269,.002],[0.,0.,0.]],u)
        shape=mix(curve,seam,cinch)
        s.tube(shape,.016-.003*cinch,col,10)
        if a<5.22:
            edge=shape[-1]
            # Trailing filament follows the curved needle and tightens against the cut edge.
            b=clip((a-3.0)/2.17)
            w=(1.-sm(4.3,5.22,a))
            if w>.005:
                if np.linalg.norm(edge-free)>.008:
                    path=along([edge,mix(edge,free,.48)+V(-.092,-.145,.016)*w*leave,free],seq(28))
                    s.tube(path,.014*w,col,9)
                path=along([shape[0],shape[0]+V(-.61,.34,.01)*w,shape[0]+V(-1.44,.0,-.07),V(-7.3,1.8,.13)],seq(47))
                s.tube(path,.014*w,col,9)
        if cinch>.51:
            k=sm(.905,.999,cinch)
            if k>.001:knot(s,anchor,col,.75*k)
            if not first:
                # Repeated superficial bites along the visible serosa
                for j,ang in enumerate([.089,.293,.51,.72]):
                    if cinch<.52+j*.106:continue
                    u=seq(45)
                    h=mix(.358,-.574,u*sm(.52+j*.106,.663+j*.106,cinch))
                    wall=Womb(s,p)
                    xyzp=wall.base(h,h,0.,ang)
                    xyzp[:,2]-=.068;xyzp[:,0]-=.022+.029*np.sin(u*pi)
                    xyzp[:,2]-=.055*np.sin(np.pi*u)
                    xyzp[:,0]+=.093*(1.-ramp(.0,.145,u)+ramp(.86,1.,u))
                    s.tube(xyzp,.016,16,9)
                    if cinch>.691+j*.088:knot(s,xyzp[27],16,.68)
def finish(s,p):
    t=p.t
    if 32.<t<34.95:
        b=sm(32.,32.85,t)-sm(34.,34.95,t)
        d,n,fr=basis(37,-.074)
        point=V(-1.252,.844+.205*cos((t-32.715)*4.18),.067)+(1.-b)*d*6.
        shaft(s,point,d,.15,.0,10)
        s.rod(point-.018*d,point,.131,11)
        s.rod(point-.021*d,point-.018*d,.084,14)
        p.irrig=point
        flow=sm(32.61,32.91,t)-sm(34.03,34.26,t)
        if flow>.007:
            goal=V(-.006,-.07+.407*cos((t-32.715)*4.18),-.201)
            u=seq(38)*sm(32.64,32.94,t)
            for j in (-1,0,1):
                path=mix(point,goal,coord(u))+xyz(.006*np.sin(12*u-32*t),.142*u*(1.-u)+j*.042*u+.006*np.sin(12*u+j-22*t),.041*j*u)
                s.tube(path,.017*(1.5-.63*abs(j))*flow*(1.+.19*np.sin(17*u-17*t)),17,k=8)
            for j in range(28):
                f=(t*2.97+j*.4389)%1.
                loc=goal+V(-(.18+.327*(1.+sin(j*31)))*f,(.59*cos(12*j)+.15)*f-1.226*f*f,.49*f*sin(5*j))
                r=(.018+.032*(1+cos(j))*.5)*(1.-f*f)*flow
                s.ball(loc,V(r,r*1.38,r),17,k=7)
    if 34.13<t<37.59:
        b=sm(34.13,35.06,t)-sm(36.54,37.59,t)
        d,n,fr=basis(46,.08)
        h=.54-1.092*p.gel
        out=float(profile(h)[0])-.198*exp(-(h/.69)**2)
        tip=V(out-.098,h,-.196)+d*(1.-b)*6.5
        shaft(s,tip,d,.108,.39,10)
        s.rod(tip,tip+.43*d,.067,12)
        s.rod(tip-.031*d,tip+.042*d,.08,11)
        if 34.93<t<36.73:s.ball(tip-.043*d,.068,18)
        p.material=tip
def action(s,p):
    expose(s,p);hystero(s,p);excision(s,p)
    stitch(s,p,1);stitch(s,p,2);finish(s,p)

