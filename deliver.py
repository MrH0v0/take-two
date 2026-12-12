"""Build the small viewing copy and verify the two encodes from start to end."""
from pathlib import Path
import subprocess,json,time,hashlib,os,re
import numpy as np
os.chdir(Path(__file__).resolve().parent)
out=Path(os.environ.get('ARCHIVE_OUT','print'))
out.mkdir(exist_ok=True)
master=out/'Take Two - Archive 4K.mp4'
share=out/'Take Two - Archive.mp4'
def run(s):
    print(' '.join(str(a) for a in s),flush=True)
    return subprocess.run(list(map(str,s)),check=True)
small=out/'Take Two - Archive Mail.mp4'
def make_share():
    temp=share.with_suffix('.rendering.mp4')
    if share.exists() or temp.exists():raise FileExistsError('Give each export a new name')
    run(['ffmpeg','-n','-nostdin','-hide_banner','-loglevel','error','-xerror','-threads','4','-i',master,'-map','0:v','-map','0:a','-map_metadata','0','-filter_threads','3',
        '-vf','scale=1920:1080:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,setsar=1','-c:v','libx264','-preset','fast','-crf','17','-threads:v','7','-g','48','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',temp])
    temp.rename(share)
def verify(file):
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
    vid,aud=probe['streams']
    assert vid['start_pts']==aud['start_pts']==0
    assert vid['codec_name']=='h264' and vid['pix_fmt']=='yuv420p' and vid['avg_frame_rate']=='24/1'
    assert int(vid['nb_frames'])==1296 and float(vid['duration'])==54
    assert aud['codec_name']=='aac' and aud['channels']==2 and abs(float(aud['duration'])-54.)<.03
    assert (vid['width'],vid['height'])==((3840,2160) if file==master else ((1920,1080) if file==share else (1280,720)))
    with file.open('rb') as h:
        lead=h.read(1024*512)
        assert b'moov' in lead and 0<lead.index(b'moov')<lead.index(b'mdat')
        h.seek(0);digest=hashlib.file_digest(h,"sha256").hexdigest()
    print('Full decode',file,flush=True)
    buf=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','4','-i',str(file),'-filter_threads','3','-an','-vf','scale=256:144:flags=bilinear,format=gray','-c:v','rawvideo','-f','rawvideo','pipe:1'])
    x=np.frombuffer(buf,np.uint8).reshape((-1,144,256))
    assert len(x)==1296
    means=x.mean((1,2)); peaks=x.max((1,2))
    diff=np.array([np.abs(x[n].astype('i2')-x[n-1]).mean() for n in range(1,len(x))])
    assert np.min(diff)>0. and np.min(peaks)>40
    loud=subprocess.run(['ffmpeg','-nostats','-hide_banner','-xerror','-i',str(file),'-vn','-af','ebur128=peak=true','-f','null','-'],text=True,capture_output=True,encoding='utf-8',errors='replace',check=True).stderr.split("Summary:")[-1]
    db=float(re.search(r'I:\s+([-\d.]+) LUFS',loud).group(1))
    pk=float(re.search(r'Peak:\s+([-\d.]+) dBFS',loud).group(1))
    assert -16<=db<=-14 and pk< -1
    highlights=[(int(i+1),round((i+1)/24,3),round(float(diff[i]),3)) for i in np.argsort(-diff)[:12]]
    report={'file':file.name,'bytes':file.stat().st_size,'sha256':digest,'frames':len(x),'minimum_peak':int(min(peaks)),'min_mean_luma':round(float(min(means)),2),'max_mean_luma':round(float(max(means)),2),'min_frame_change':round(float(min(diff)),4),'largest_frame_changes':highlights,'lufs':db,'true_peak':pk}
    Path('proofs',file.stem+'.json').write_text(json.dumps(dict(report=report,streams=probe),indent=2),encoding='utf-8')
    print(file,report['frames'],report['bytes'],db,pk,report['min_frame_change'],flush=True)
    return x
if __name__=='__main__':
    if not Path('assets/archive.enabled').is_file():raise SystemExit('Run python prepare.py --archive first.')
    if not master.exists():
        from film import render
        render(master)
    if not share.exists():make_share()
    a,b=verify(master),verify(share)
    delta=np.array([np.abs(i.astype('i2')-j).mean() for i,j in zip(a,b)])
    print('Viewing copy difference in mean luma code value per pixel',np.average(delta),'maximum across frames',max(delta))
    assert max(delta)<2
    print('Complete',flush=True)
