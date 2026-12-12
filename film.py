"""Direct render to a BT.709 MP4. No numbered frames or external service needed."""
from render import Studio,Path,time,argparse
import subprocess
import shutil,json,os
FPS=24
TITLE='Take Two | Archive Cut'
def render(output,width=3840,samples=4,duration=54.,offset=0.,silent=False,crf=16):
    if width<32 or width%32 or not 1<=samples<=4:
        raise ValueError('Use a positive width divisible by 32, with one to four samples.')
    if offset<0 or duration<=0 or offset+duration>54.000001:
        raise ValueError('The chosen interval must fit within 54 seconds.')
    h=width*9//16
    total=round(duration*FPS)
    out=Path(output)
    if out.exists():raise FileExistsError(f'Choose a new output path: {out}')
    out.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(out.parent).free<980*1024**2: raise OSError('Keep 980 MB free before exporting')
    scratch=out.with_suffix('.rendering.mp4')
    if scratch.exists(): raise FileExistsError(scratch)
    enc=Studio(width,h)
    enc.samples=samples
    title=TITLE if enc.archive else 'Take Two | Studio Print'
    enc.frame_rate=FPS
    cmd=['ffmpeg','-hide_banner','-v','warning','-nostdin','-n','-f','rawvideo','-framerate',str(FPS),'-pix_fmt','rgb24','-s:v',f'{width}x{h}','-i','pipe:0','-ss',str(offset),'-t',str(duration),'-i','assets/score.wav',
         '-map','0:v','-map','1:a','-filter_threads','3','-vf','vflip,scale=iw:ih:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1',
         '-c:v','libx264','-threads:v','5','-preset','fast','-crf',str(crf),'-maxrate','70M','-bufsize','100M','-profile:v','high','-g','48','-x264-params','aq-mode=3:aq-strength=0.78:rc-lookahead=25','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
         '-c:a','aac','-b:a','320k','-ar','48000','-metadata','title='+title,'-metadata','comment=An independent film for OpenAI. Original score: Again? (Coda). Blossom mark by OpenAI. See Credits.md.',
         '-metadata:s:a:0','language=und','-metadata:s:v:0','language=eng','-movflags','+faststart',str(scratch)]
    if silent:
        cmd=cmd[:cmd.index('-ss')]+cmd[cmd.index('-filter_threads'):cmd.index('-c:a')]+['-an','-movflags','+faststart',str(scratch)]
    print('Output',out,flush=True)
    start=time.perf_counter()
    delay=float(os.environ.get('PRINT_REST','0.'))
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=2**20) as p:
        try:
            for n in range(total):
                pic=enc.frame(n/FPS+offset)
                if delay>0:time.sleep(delay)
                if len(pic)!=width*h*3:raise RuntimeError('Incomplete readback')
                if p.stdin.write(pic)!=len(pic):raise RuntimeError('Incomplete write')
                if n%96==0 or n==total-1:
                    elapsed=time.perf_counter()-start
                    print(f'{n+1:4d}/{total} | {elapsed:.1f} s | {(n+1)/elapsed:.2f} fps | {shutil.disk_usage(out.parent).free//2**20} MiB free',flush=True)
                    if shutil.disk_usage(out.parent).free<550*1024**2:raise OSError('Stopping with less than 550 MB of free space')
        finally:
            p.stdin.close()
    if p.returncode:raise RuntimeError('Encoding failed: '+str(p.returncode))
    details=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(scratch)]))
    v=details['streams'][0]
    assert (v['width'],v['height'],v['nb_frames'])==(width,h,str(total))
    if not silent:
        a=details['streams'][1]
        assert a['codec_name']=='aac' and abs(float(a['duration'])-duration)<.025
    scratch.rename(out)
    print('Ready',out.resolve(),out.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file')
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--offset',type=float,default=0)
    p.add_argument('--duration',type=float,default=None)
    p.add_argument('--silent',action='store_true')
    p.add_argument('--crf',type=int,default=16)
    a=p.parse_args()
    render(a.file,a.width,a.samples,54.-a.offset if a.duration is None else a.duration,a.offset,a.silent,a.crf)
