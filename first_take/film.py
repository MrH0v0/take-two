"""Direct render to a BT.709 MP4. No numbered frames or external service needed."""
from render import Engine,Path,subprocess,time,argparse
import hashlib,shutil, json
FPS=24
TITLE='A Flower for OpenAI'
def render(output,width=3840,samples=4,duration=60.,offset=0.,plain=False,crf=15):
    h=width*9//16
    total=round(duration*FPS)
    out=Path(output)
    if out.exists():raise FileExistsError(f'Choose a new output path: {out}')
    out.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(out.parent).free<1350*1024**2: raise OSError('Keep 1.35 GB free before exporting')
    scratch=out.with_suffix('.rendering.mp4')
    if scratch.exists(): raise FileExistsError(scratch)
    enc=Engine(width,h)
    enc.titles=not plain
    enc.samples=samples
    enc.fps=FPS
    cmd=['ffmpeg','-hide_banner','-v','warning','-nostdin','-n','-f','rawvideo','-framerate',str(FPS),'-pix_fmt','rgb24','-s:v',f'{width}x{h}','-i','pipe:0','-ss',str(offset),'-t',str(duration),'-i','assets/score.wav',
         '-map','0:v','-map','1:a','-filter_threads','3','-vf','vflip,scale=iw:ih:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1',
         '-c:v','libx264','-threads:v','7','-preset','fast','-crf',str(crf),'-profile:v','high','-g','48','-x264-params','aq-mode=3:aq-strength=0.78:rc-lookahead=25','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
         '-c:a','aac','-b:a','320k','-ar','48000','-metadata','title='+TITLE,'-metadata','comment=An independent birthday tribute. December 11, 2015 – December 11, 2026. Original score: Made with You.',
         '-metadata:s:a:0','language=und','-metadata:s:v:0','language=eng','-movflags','+faststart',str(scratch)]
    print('Output',out,flush=True)
    start=time.perf_counter()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=2**20) as p:
        try:
            for n in range(total):
                pic=enc.frame(n/FPS+offset)
                if len(pic)!=width*h*3:raise RuntimeError('Incomplete readback')
                if p.stdin.write(pic)!=len(pic):raise RuntimeError('Incomplete write')
                if n%96==0 or n==total-1:
                    elapsed=time.perf_counter()-start
                    print(f'{n+1:4d}/{total} | {elapsed:.1f} s | {(n+1)/elapsed:.2f} fps | {shutil.disk_usage(out.parent).free//2**20} MiB free',flush=True)
                    if shutil.disk_usage(out.parent).free<768*1024**2:raise OSError('Stopping with less than 768 MB of free space')
        finally:
            p.stdin.close()
    if p.returncode:raise RuntimeError('Encoding failed: '+str(p.returncode))
    details=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(scratch)]))
    v,a=details['streams'][:2]
    assert (v['width'],v['height'],v['nb_frames'])==(width,h,str(total))
    assert a['codec_name']=='aac' and abs(float(a['duration'])-duration)<.025
    scratch.rename(out)
    print('Ready',out.resolve(),out.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file')
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--offset',type=float,default=0)
    p.add_argument('--duration',type=float,default=60.)
    p.add_argument('--clean',action='store_true')
    p.add_argument('--crf',type=int,default=15)
    a=p.parse_args()
    render(a.file,a.width,a.samples,a.duration,a.offset,a.clean,a.crf)
