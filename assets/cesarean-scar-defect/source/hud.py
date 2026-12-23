from core import *
from anatomy import bform
from PIL import ImageFilter
WHITE=(246,251,255)
MINT=(106,230,218)
SOFT=(199,220,231)
LIGHT=(255,206,153)
@lru_cache(None)
def font(sz,f='m'):
    return ImageFont.truetype('C:/Windows/Fonts/'+{'b':'Noto Sans SC Bold (TrueType).otf','m':'Noto Sans SC Medium (TrueType).otf','r':'Noto Sans SC (TrueType).otf','n':'arialbd.ttf'}[f],sz)
@lru_cache(250)
def caption(string,sz,face,color):
    ft=font(sz,face)
    w=int(ft.getlength(string))+30
    im=Image.new('RGBA',(w,sz*2+12))
    d=ImageDraw.Draw(im)
    d.text((15,sz+6),string,font=ft,fill=(4,15,26,212),stroke_width=3,stroke_fill=(4,15,26,170),anchor='lm')
    im=im.filter(ImageFilter.GaussianBlur(4))
    ImageDraw.Draw(im).text((15,sz+4),string,font=ft,fill=color,anchor='lm')
    return im
def put(img,x,y,string,sz=34,face="m",color=WHITE,alpha=1.,align='l'):
    if alpha<=.005:return
    label=caption(string,sz,face,color)
    if align=='r':x-=label.width-30
    elif align=='c':x-=(label.width-30)/2
    if alpha<.999:
        label=label.copy()
        label.putalpha(label.getchannel(3).point(lambda i:i*alpha))
    img.alpha_composite(label,(int(round(x))-15,int(round(y))-sz-4))
@lru_cache(None)
def backdrop():
    # Soft darkening under titles only
    v,u=np.mgrid[0:1080:4,0:1920:4]
    m=ramp(825,295,u)*ramp(572,885,v)*.88
    bg=np.zeros((*m.shape,4),dtype='u1');bg[:,:,:3]=[5,21,35];bg[:,:,3]=np.round(255*m)
    return Image.fromarray(bg).resize((1920,1080),Image.Resampling.BILINEAR)
def leader(img,cam,pt,tx,ty,title,alpha,accent=False):
    if alpha<=.003:return
    x,y=cam.loc(pt)
    right=tx>x
    sign=1 if right else -1
    end=tx-20*sign
    middle=end-sign*min(abs(x-end)*.62,143.)
    pad=16;left=int(min(x,end))-pad;top=int(min(y,ty))-pad
    if max(abs(x-end),abs(y-ty))>1450:return
    size=int(abs(x-end))+pad*2,int(abs(y-ty))+pad*2
    imgL=Image.new('RGBA',(size[0]*2,size[1]*2))
    d=ImageDraw.Draw(imgL)
    points=[(2*(a-left),2*(b-top)) for a,b in [(x,y),(middle,ty),(end,ty)]]
    c=LIGHT if accent else MINT
    a=round(255*alpha)
    x0,y0=points[0]
    d.line(points,fill=(2,12,25,round(141*alpha)),width=8,joint='curve')
    d.line(points,fill=(*((248,219,183) if accent else (226,242,246)),round(237*alpha)),width=4,joint='curve')
    d.ellipse((x0-20,y0-20,x0+20,y0+20),fill=(6,32,47,round(210*alpha)),outline=(*c,a),width=3)
    d.ellipse((x0-8,y0-8,x0+8,y0+8),fill=(*c,a))
    img.alpha_composite(imgL.resize(size,Image.Resampling.LANCZOS),(left,top))
    put(img,tx,ty,title,36 if accent else 34,'b' if accent else 'm',LIGHT if accent else WHITE,alpha,'l' if right else 'r')
def labels(p,cam):
    t=p.t
    img=backdrop().copy()
    def fade(a,b,dl=.24):
        return sm(a,a+dl,t)*sm(b,b-dl,t)
    def label(pt,x,y,txt,a,b,accent=False):
        leader(img,cam,pt,x,y,txt,fade(a,b),accent)
    # Title and orientation mark
    hd=max(fade(-.5,6.28,.48),fade(37.35,41.,.58))
    if hd>0:
        d=ImageDraw.Draw(img)
        d.rounded_rectangle((84,90,134,96),3,fill=MINT+(round(255*hd),))
        put(img,152,91,'宫腹腔镜联合手术',33,'m',MINT,hd)
        put(img,81,164,'子宫切口憩室修补术',54,'b',WHITE,hd)
        put(img,83,238,'女性盆腔正中矢状面',30,'r',SOFT,hd)
        # small anterior / posterior direction key
        put(img,1578,92,'前',29,'m',SOFT,hd)
        put(img,1801,92,'后',29,'m',SOFT,hd)
        d=ImageDraw.Draw(img)
        c=SOFT+(round(207*hd),)
        d.line([(1630,94),(1776,94)],c,2)
        for j,k in [(1630,1),(1776,-1)]:
            d.line([(j+12*k,86),(j,94),(j+12*k,102)],c,3)
    # Opening anatomical labels
    label((1.91,3.07,.04),1557,266,'子宫肌层',-.5,5.98)
    label((.89,2.10,-.11),1557,422,'子宫腔',-.5,5.98)
    label((2.04,-1.87,.03),1557,824,'宫颈',-.5,5.98)
    label((.658,-.04,.06),1557,606,'切口憩室',-.5,6.18,True)
    bx,by,rx,ry=bform(p)
    label((bx-.28,by+.24,-.04),542,624,'膀胱',-.5,5.99)
    label((-1.014,.197,-.036),542,456,'膀胱子宫反折腹膜',.44,5.99)
    # Bladder dissection
    label((bx-.27,by+.48,-.03),306,545,'膀胱充盈',6.03,9.46)
    if hasattr(p,'lap'):label(p.lap+V(-.39,.202,-.05),335,249,'腹腔镜',7.18,10.03)
    label((-.72,.621,-.036),535,365,'反折腹膜',7.67,9.17)
    label((.659,-.04,.07),1642,555,'憩室',8.79,13.03,True)
    label((bx-.09,by+.74,-.047),280,593,'膀胱',10.84,13.06)
    # Hysteroscopic light and scar removal
    label((.63,-.02,.035),552,358,'憩室',13.1,15.02,True)
    if hasattr(p,'hyst'):
        label(p.hyst+V(.047,-.527,.12),1602,703,'宫腔镜',13.74,17.94)
    label((.245,-.05,.015),518,404,'透光区',15.10,17.14,True)
    if hasattr(p,'hook'):label(p.hook+V(-.24,.18,.06),344,372,'电钩',17.55,20.15)
    label((.708,-.22,.041),1626,675,'瘢痕组织',17.24,19.19,True)
    label((.694,.714,.041),1641,301,'健康肌层',19.34,21.27)
    # Sutures
    if hasattr(p,'holder'):
        w=max(fade(21.90,23.76),fade(27.42,29.24))
        leader(img,cam,p.holder+V(-.492,.325,.106),272,511,'持针器',w)
    label((.82,.628,.015),1707,301,'肌层',21.43,24.4)
    label((.949,.008,.089),1678,486,'第一层',25.70,29.51)
    label((.5,.78,.035),1669,292,'肌层',29.70,32.10)
    label((.233,.422,.088),553,393,'第二层',31.02,32.31)
    label((.948,-.093,.081),1658,635,'第一层',29.52,32.31)
    # Final steps
    if hasattr(p,'irrig'):label(p.irrig+V(-.224,.187,-.001),301,450,'冲洗管',32.74,34.34)
    label((-.067,.221,-.398),494,513,'防粘连材料',36.09,37.88)
    label((.55,.022,.069),1545,596,'修补处',37.48,41.,True)
    label((1.88,3.034,.044),1545,294,'子宫肌层',37.91,41.)
    label((2.04,-1.87,.03),1545,811,'宫颈',37.91,41.)
    label((bx-.16,by+.17,-.03),518,675,'膀胱',37.8,41.)
    chapters=[
        (0.,6.,'子宫切口憩室 CSD',[(0,'子宫下段前壁凹陷，局部肌层变薄')]),
        (6.,13.,'下推膀胱、暴露憩室',[(6,'经导尿管注水，使膀胱充盈'),(7.96,'切开膀胱子宫反折腹膜'),(10.12,'锐性分离后，向下推开膀胱')]),
        (13.,21.,'切除瘢痕组织',[(13,'经宫颈置入宫腔镜'),(15.03,'透光试验定位憩室'),(17.25,'用电钩切除瘢痕，直至露出健康肌层')]),
        (21.,32.,'双层叠瓦式缝合',[(21,'第一层缝合，对合肌层切缘'),(26.5,'第二层缝合，重叠加固浆肌层'),(30.76,'切缘重叠，增加修补处肌层厚度')]),
        (32.,40.,'修补完成',[(32,'冲洗创面'),(34.75,'在创面覆盖防粘连材料'),(37.56,'子宫下段前壁恢复连续，轮廓平整')])]
    for i,(a,b,name,cues) in enumerate(chapters):
        alpha=fade(a if i else -1,b if i!=4 else 41.,.176)
        if alpha<=0:continue
        put(img,83,792,'%02d'%(i+1),49,'n',MINT,alpha)
        d=ImageDraw.Draw(img)
        for j in range(5):
            x0=166+71*j
            d.rounded_rectangle((x0,792,x0+60,798),3,fill=((69,148,152) if j<i else (66,93,111))+(int(255*alpha),))
            if j==i:d.rounded_rectangle((x0,792,x0+60,798),3,fill=MINT+(int(255*alpha),))
        put(img,81,870+round(8*(1.-alpha)),name,54,'b',WHITE,alpha)
        for j,(st,subtitle) in enumerate(cues):
            a0=st if st>0 else -1
            a1=cues[j+1][0] if j+1<len(cues) else (b if b<40 else 41.)
            aa=fade(a0,a1,.167)
            if aa>0:put(img,84,957,subtitle,32,'m',SOFT,aa)
    return img

