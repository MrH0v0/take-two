# Take Two

First we made a film about a flower. Then we made a flower out of the film.

![Eleven strips of film fold into six loops on a birthday card. The sprocket holes seal into black enamel.](docs/take-two.webp)

A 54-second birthday film for OpenAI, made with Codex. The movie runs at 24 fps. Python builds the geometry, GLSL lights it and FFmpeg records the frames. The music, the pencil test and even the first film are here too.

[中文说明](README.zh-CN.md) · [Shot and music credits](Credits.md) · [MIT license](LICENSE)

## Render a first shot

Use Python 3.11, a desktop OpenGL 4.3 driver, and FFmpeg with libx264 and ffprobe on PATH. Run these commands from the repository root in a Python environment of your choice. Tested on Windows with an RTX 4060 Laptop GPU.

~~~sh
python -m pip install -r requirements.txt
python prepare.py
python film.py preview.mp4 --width 1280 --samples 2 --offset 42 --duration 12
~~~

Open **preview.mp4** to see the flower fold into the knot. For a single frame, try `python render.py -w 1280 -s 2 -p still 46.8` and open `proofs/still46.8.jpg`. Each video render expects a fresh filename.

## Choose what runs through the projector

**Studio Print** is the offline edition shown above. It reuses our first film on the strips, along with the original music, hand-drawn test, letter and final sculpture. Once the dependencies are installed, this path needs no internet connection or model API.

~~~sh
python prepare.py --studio
python film.py studio.mp4 --width 1920 --samples 4
~~~

**Archive Cut** is the edition with OpenAI history inside the film. It includes the robot hand, the avocado chair and three moving Sora shots. This step downloads the missing artwork from the publishers, fetches fonts, and builds the exposure sheets locally. See [the source inventory](sources.json) for the exact links. External files may change or disappear. If a download fails, rerun the preparation command to resume. The studio print remains available.

~~~sh
python prepare.py --archive
python film.py archive-4k.mp4 --width 3840 --samples 4 --crf 16
~~~

The renderer remembers the last successful choice. Both prints use compact copies of the first take and the mix to keep the repository small. Rebuilding the music and supplying full-resolution footage are optional. Output can vary with drivers, media encoders and upstream images.

## Where to look

| Time | What happens | Source |
| --- | --- | --- |
| 00:05.5 | The leader reads **TAKE 2**. The numeral stays put while the drawing grows. | [Lettering](lettering.py) · [Print shader](gl/print.frag) |
| 00:07.5 | A 45 × 32 light table turns 1,440 exposures into the number eleven. | [Contact sheet](prepare.py) · [Meshes](shape.py) |
| 00:16 | The projector shows 48 pencil drawings, two frames apiece. | [Drawings](drawn.py) |
| 00:20 | A spiral opens into eleven separate strips, then eleven petals. | [Camera](camera.py) · [Archive layout](emulsion.py) |
| 00:42.7 | Five petals rewind. Six rise from the paper and interlock. | [Strip geometry](shape.py) · [Guide curves](rails.py) |
| 00:47 | Moving light closes the perforations and leaves black enamel. | [Film and enamel](gl/ribbon.frag) |

To edit the Archive Cut, change a `strip(...)` call in [emulsion.py](emulsion.py) and run `python emulsion.py`. Shot 5 is the overhead vortex. Letters A through K name the strips. If you move the camera, run `python analyze.py` before rebuilding the plates to measure which way each exposure faces.

## Sound and the first take

The film includes a compact stereo mix. To edit the orchestration, run the following commands. The first fetches the 87 CC0 recordings listed in [instruments.json](stock/instruments.json) and checks their hashes. The second writes a new 24-bit mix to `assets/score.wav`.

~~~sh
python prepare.py --instruments
python score.py
~~~

The glass flower in the opening frames has its own [renderer](first_take/render.py) and [score](first_take/score.py). With the instrument library prepared, you can rebuild that one-minute film and feed it into the projector. Paths for the first renderer are relative to `first_take/`.

~~~sh
python prepare.py --fonts
python first_take/score.py
python first_take/film.py ../flower.mp4 --width 1920 --samples 4
python prepare.py --first-take flower.mp4
~~~

The optional `lettering.py` pass also needs Consolas Bold and Impact on Windows. The rendered letter plates are already included. Run `python -m unittest discover -s tests` to check the camera, film topology, stock and sound without network access.

## License and credits

The [MIT license](LICENSE) applies to the original project code, shaders, scores and original film elements. The OpenAI name, product marks and Blossom belong to OpenAI. The guide curves describe our interpretation of the Blossom for this independent tribute. No trademark rights are granted.

The separate Archive Cut downloads retain their respective rights. Google Fonts are under the SIL Open Font License. Instrument recordings are CC0. See [Credits.md](Credits.md) for attribution and source links.
