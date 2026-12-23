from hud import labels
from tools3d import *
import subprocess, imageio_ffmpeg, time, pathlib
from pathlib import Path
fps=30
w=1920;h=1080
exe=imageio_ffmpeg.get_ffmpeg_exe()
root=Path('../videos')
name='宫腹腔镜联合子宫切口憩室修补术'
dest=root/(name+'.mp4')
parts=[0,6,13,21,32,40]
def process(start=0,stop=5):
    r=Render(w,h,4)
    t0=time.time()
    for j in range(start,stop):
        a,b=parts[j:j+2]
        lo,hi=a*fps,b*fps
        cmd=[exe,'-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-s','1920x1080','-framerate',str(fps),'-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-profile:v','high','-level:v','4.1','-crf','16','-threads','4','-preset','veryfast','-g','60','-movflags','+faststart','part%d.mp4'%j]
        enc=subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
        frozen=None
        try:
            for i in range(lo,hi):
                t=i/fps
                cam=camera(t);p=Phase(t)
                cacheable=(t<5.48 or 15.055<t<16.66 or 37.61<t)
                if frozen is not None and cacheable and t<5.48:
                    s=frozen
                else:
                    s=Scene()
                    anatomy(s,p)
                    if cacheable:frozen=s
                    action(s,p)
                hd=labels(p,cam)
                frame=r.frame(s,cam,hd,p.lit,p.burn,t)
                enc.stdin.write(frame)
                if i in [60,259,354,480,562,686,793,944,1009,1106,1180]:
                    img=Image.frombytes('RGB',(w,h),frame)
                    img.save('full%d.jpg'%i,quality=96)
                    if i==60:img.save(root/'子宫切口憩室_解剖标注.png')
                if i%60==0:print('%04d / 1200   %.1f s elapsed'%(i,time.time()-t0),flush=True)
        finally:
            enc.stdin.close()
            code=enc.wait()
        if code!=0:raise RuntimeError(code)
        print('Segment',j+1,'completed at',round(time.time()-t0,2),flush=True)
def assemble():
    Path('join.txt').write_text(''.join("file 'part%d.mp4'\n"%j for j in range(5)))
    subprocess.run([exe,'-loglevel','error','-y','-f','concat','-safe','0','-i','join.txt','-map','0:v:0','-c','copy','-metadata','title='+name,'-movflags','+faststart',str(dest)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    print('movie',dest.stat().st_size,flush=True)
if __name__=='__main__':
    if len(sys.argv)==1:process();assemble()
    elif sys.argv[1]=='join':assemble()
    else:process(int(sys.argv[1]),int(sys.argv[2]))

