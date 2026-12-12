"""A two-pass 720p encode for attachment, with a decoded-picture comparison."""
from deliver import *

if small.exists():raise FileExistsError(small)
common=['ffmpeg','-v','error','-hide_banner','-nostdin','-xerror','-threads','4','-i',share,
  '-map','0:v:0','-filter_threads','2','-vf','scale=1280:720:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1',
  '-c:v','libx264','-threads:v','6','-g','60','-preset','fast','-b:v','1910k','-passlogfile','proofs/attachment',
  '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
run(common+['-pass','1','-an','-f','null','-'])
run(common+['-pass','2','-map','0:a:0','-c:a','copy','-movflags','+faststart','-n',small])
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(small)]))
v,a=data['streams']
assert (v['width'],v['height'],int(v['nb_frames']))==(1280,720,1296)
assert a['channels']==2 and abs(float(a['duration'])-54)<.03
assert small.stat().st_size<17_000_000
stats=subprocess.run(['ffmpeg','-hide_banner','-nostats','-xerror','-threads','3','-i',str(share),'-threads','3','-i',str(small),'-filter_complex_threads','3','-lavfi','[0:v]scale=1280:720:flags=lanczos+accurate_rnd[x];[x][1:v]ssim','-f','null','-'],capture_output=True,check=True,encoding='utf-8',errors='replace').stderr
ssim=[x for x in stats.splitlines() if 'SSIM Y:' in x][-1]
print(small,small.stat().st_size,ssim)
Path('proofs/attachment.json').write_text(json.dumps(dict(data=data,similarity=ssim),indent=2),encoding='utf8')

verify(small)
