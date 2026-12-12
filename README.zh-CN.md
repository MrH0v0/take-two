# Take Two · 第二次开拍

第一遍，我们给一朵花拍了部电影。第二遍，我们把电影折成了一朵花。

这是给 OpenAI 十一周年的一份独立贺礼。全片 54 秒，24 帧每秒。Python 生成动画和乐谱，GLSL 绘制胶片、晨光和黑色珐琅，FFmpeg 负责录制。

## 先看最后十二秒

在仓库根目录运行。建议使用 Python 3.11，显卡驱动需要支持桌面 OpenGL 4.3。请将带 libx264 的 FFmpeg 和 ffprobe 加入 PATH。已在 Windows 与 RTX 4060 Laptop GPU 上实测。

~~~sh
python -m pip install -r requirements.txt
python prepare.py
python film.py preview.mp4 --width 1280 --samples 2 --offset 42 --duration 12
~~~

打开根目录下的 `preview.mp4` 就能看到十一条胶片收成六股，最后变成立体的 Blossom。每次导出请用新的文件名。只想看某一帧，可以运行 `python render.py -w 1280 -s 2 -p still 46.8`，结果保存在 `proofs/still46.8.jpg`。

## 渲染整片

**离线版**把第一部玻璃花短片印在胶片上。依赖安装好后可以完全离线渲染。

~~~sh
python prepare.py --studio
python film.py studio.mp4 --width 1920 --samples 4
~~~

**档案版**对应最终剪辑。胶片里会出现机械手、牛油果椅、ChatGPT、Codex 和三段会动的 Sora 画面。下面的命令从[公开来源](sources.json)下载缺少的素材和字体，再在本机排版。中断后重跑即可续取。上游素材可能变化或下线，遇到这种情况仍可切回离线版。

~~~sh
python prepare.py --archive
python film.py archive-4k.mp4 --width 3840 --samples 4 --crf 16
~~~

工程会记住上次成功选择的版本。两版都用了压缩的片头胶片和配乐，方便直接克隆。要重新制作无损配乐或完整的第一部电影，可以参照[英文说明](README.md#sound-and-the-first-take)。常规渲染无需模型 API。

## 改自己的版本

- 第 5 秒的「2」是第二次开拍的场记号。修改 [lettering.py](lettering.py) 可以重排引片和贺卡。仓库已附字版，重新排字时才需要 Windows 的 Consolas Bold 和 Impact。
- 要换第 23 秒旋转胶片里的画面，先准备档案版，再改 [emulsion.py](emulsion.py) 中 `strip(5, ...)` 的排列并运行 `python emulsion.py`。A 到 K 对应十一条胶片。
- 相机和焦点在 [camera.py](camera.py)，胶片的三维曲线与收束动作在 [shape.py](shape.py)，珐琅材质在 [ribbon.frag](gl/ribbon.frag)。
- 在仓库根目录运行 `python -m unittest discover -s tests`，可以离线检查相机、网格、胶片和声音。

## 授权

项目原创代码、着色器、乐谱和原创影片元素采用 [MIT](LICENSE)。OpenAI 名称、产品标识和 Blossom 的商标权归 OpenAI。档案版从外部取得的素材保留各自的权利。字体使用 SIL OFL，乐器录音为 CC0。详见[来源和署名](Credits.md)。
