from deliver import out,master,run,Path,subprocess,json,np
from PIL import Image
import io,hashlib
from sheet import arrange
picture=out/'Inside the Film.mp4'
def shot(t,filename):
    if filename.exists():raise FileExistsError(filename)
    data=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-ss',str(t),'-threads','3','-i',str(master),'-an','-filter_threads','2','-vf','scale=iw:ih:in_color_matrix=bt709:out_color_matrix=bt601:flags=accurate_rnd+lanczos:out_range=pc','-frames:v','1','-c:v','mjpeg','-pix_fmt','yuvj444p','-q:v','2','-f','image2pipe','pipe:1'])
    im=Image.open(io.BytesIO(data))
    assert im.size==(3840,2160)
    im.verify()
    filename.write_bytes(data)
    print(filename.name,len(data),flush=True)
def read(file,t):
    frame=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-ss',str(t),'-threads','3','-i',str(file),'-an','-filter_threads','2','-vf','scale=768:432:flags=area:in_color_matrix=bt709','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
    return Image.frombytes('RGB',(768,432),frame)
if __name__=='__main__':
    assert master.is_file()
    for t,name in [(21.42,'A Little History'),(23.75,'Spiral'),(42.42,'The Card'),(53.625,'Blossom')]:
        f=out/(name+'.jpg')
        if not f.exists():shot(t,f)
    if not picture.exists():
        tmp=picture.with_suffix('.rendering.mp4')
        run(['ffmpeg','-v','error','-hide_banner','-nostdin','-xerror','-n','-ss','20.00','-threads','4','-i',master,'-t','15.5','-map','0:v:0','-map','0:a:0','-map_metadata','-1','-filter_threads','3',
            '-vf','scale=1920:1080:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,setsar=1','-c:v','libx264','-threads:v','5','-pix_fmt','yuv420p','-preset','fast','-crf','17','-g','48','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
            '-af','afade=t=in:st=0:d=0.10,afade=t=out:st=14.93:d=0.57','-c:a','aac','-b:a','256k','-ar','48000','-metadata','title=Inside the Film | Take Two, Archive Cut','-metadata','comment=An excerpt from an independent birthday film for OpenAI. Archival images and Sora excerpts from OpenAI.','-movflags','+faststart',tmp])
        tmp.rename(picture)
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(picture)]))['streams']
    v,a=streams
    assert (v['width'],v['height'],int(v['nb_frames']))==(1920,1080,372)
    assert abs(float(a['duration'])-15.5)<.01
    run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','4','-i',picture,'-map','0:v:0','-map','0:a:0','-f','null','-'])
    print('Preview OK',picture.stat().st_size,v['nb_frames'],v['duration'],a['duration'],flush=True)
    edit=(1.8,11.95,13.67,15.4,20.36,21.42,22.39,23.12,23.75,24.51,25.65,26.96,27.79,29.63,31.6,34.45,42.42,46.79,48.77,53.625)
    frames=[(t,read(master,t)) for t in edit]
    arrange(frames,396,'verified')
    for t,im in frames:
        if t in (21.42,23.75,26.96,34.45):
            diff=np.abs(np.array(im,dtype='i2')-np.array(read(picture,t-20),dtype='i2'))
            print('Comparison',t,round(float(diff.mean()),4))
            assert diff.mean()<4.
    proof=dict(bytes=picture.stat().st_size,sha256=hashlib.file_digest(picture.open('rb'),'sha256').hexdigest(),v=v,a=a)
    Path('proofs/preview.json').write_text(json.dumps(proof,indent=2))
