"""Opt-in inputs for the archival print and the two orchestral scores.

Downloaded materials stay in ignored directories. Run from prepare.py.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import time
from urllib.parse import quote, urlparse

import requests
from PIL import Image

FONTS = {
    "InstrumentSerif-Regular.ttf": ("instrumentserif", "498efd461f6ddfcb7a111bf9a565709d2085d48201d501ead960d93e84ffbb88"),
    "InstrumentSerif-Italic.ttf": ("instrumentserif", "08939b8bdf534afec24ae0ef5e03f948940cd9a8fe08e7fecbad040e62327385"),
    "DMSans[opsz,wght].ttf": ("dmsans", "8cd08d97e89c24d0aa92edd2f0f4c8ee6195eee9b7c9f154865a58b02f0c1c0d"),
    "Caveat[wght].ttf": ("caveat", "0bdb6b660482d31531b3945849fba5916b3ef8695da7024a9e6b9ee3c4157988"),
}
REFERENCE = "https://images.ctfassets.net/kftzwdyauwt9/3hUGLn3ypllZ0oa01qOYVq/28e8188e6f11b84c3e876569d492734f/Blossom_Light.svg"
REF_HASH = "01485e70cea6df8422f5abc643fbbd3c153442cc41da0e7d8e7451801ebf26e2"
ASSETS = Path("assets")


def fetch(url, prefix=None):
    """Read a bounded prefix for video. A server may ignore the Range header."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {
        "cdn.openai.com", "images.ctfassets.net", "raw.githubusercontent.com"
    }:
        raise ValueError("Unexpected source URL")
    headers = {"Range": f"bytes=0-{prefix-1}"} if prefix else {}
    for attempt in range(3):
        try:
            with requests.get(url, headers=headers, timeout=(8, 40), stream=True) as r:
                r.raise_for_status()
                buf = bytearray()
                for chunk in r.iter_content(128 * 1024):
                    buf.extend(chunk)
                    if prefix and len(buf) >= prefix:
                        return bytes(buf[:prefix])
                    if len(buf) > 64 * 1024 * 1024:
                        raise ValueError("Unexpectedly large media response")
                return bytes(buf)
        except requests.RequestException as err:
            if (err.response is not None and err.response.status_code in (401, 403, 404)) or attempt == 2:
                raise
            time.sleep(1 + 2 * attempt)


def save(target, data):
    tmp = target.with_name(target.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(target)


def checked(target, url, digest):
    data = target.read_bytes() if target.is_file() else fetch(url)
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"{target} changed. Check the source and checksum before using a new version.")
    if not target.exists():
        save(target, data)


def batch(jobs, workers):
    failures = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        running = {pool.submit(fn, *args): key for key, (fn, *args) in jobs.items()}
        for i, job in enumerate(as_completed(running), 1):
            try:
                job.result()
            except Exception as err:
                failures[running[job]] = str(err)
            if i % 10 == 0 or i == len(jobs):
                print(f"Checked {i}/{len(jobs)} inputs", flush=True)
    if failures:
        for key, message in failures.items():
            print(f"{key}: {message}", flush=True)
        raise SystemExit("Some inputs are unavailable. Re-run to resume, or run python prepare.py --studio.")


def typefaces():
    jobs = {}
    for name, (dir_name, digest) in FONTS.items():
        url = f"https://raw.githubusercontent.com/google/fonts/main/ofl/{dir_name}/{quote(name)}"
        jobs[name] = (checked, ASSETS / name, url, digest)
    batch(jobs, 3)


def instruments():
    folder = ASSETS / "orchestra"
    folder.mkdir(exist_ok=True)
    jobs = {}
    for name, (repo, path, digest) in json.loads(Path("stock/instruments.json").read_text("utf8")).items():
        if name != Path(name).name or not name.endswith(".wav"):
            raise ValueError("Unexpected sample name")
        url = f"https://raw.githubusercontent.com/sgossner/{repo}/master/{quote(path)}"
        jobs[name] = (checked, folder / name, url, digest)
    batch(jobs, 4)


def encode_image(data, key):
    with Image.open(BytesIO(data)) as original:
        original.thumbnail((960, 720) if key == "d0" else (1050, 1050), Image.Resampling.LANCZOS)
        out = BytesIO()
        if key in {"d0", "i0", "e28"}:
            original.convert("RGB").save(out, "JPEG", quality=95 if key=="d0" else 96)
        else:
            original.convert("RGB").save(out, "JPEG", quality=96, subsampling=0)
        return out.getvalue()


def ffmpeg(data, filters, output):
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-threads", "2", "-i", "pipe:0",
         "-an", "-filter_threads", "2", "-vf", filters, *output, "pipe:1"],
        input=data, capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace")[:250])
    return result.stdout


def video(data, frame, sequence, key):
    # The input is just the beginning of a movie. Require the exact number of
    # complete frames we need, never an arbitrary partial sheet.
    still = ffmpeg(data, "scale=864:-2", ["-frames:v", "1", "-pix_fmt", "yuvj444p",
                                         "-q:v", "2", "-c:v", "mjpeg", "-f", "image2pipe"])
    with Image.open(BytesIO(still)) as image:
        image.verify()
    save(frame, still)
    if sequence is None:
        return
    scale = "scale=324:576:flags=lanczos,transpose=1" if key == "s7" else "scale=576:324:flags=lanczos"
    raw = ffmpeg(data, "fps=24," + scale, ["-frames:v", "96", "-c:v", "rawvideo", "-pix_fmt", "rgb24", "-f", "rawvideo"])
    stride = 576 * 324 * 3
    if len(raw) != stride * 96:
        raise ValueError(f"Only {len(raw)//stride} of 96 frames decoded")
    sheet = Image.new("RGB", (576*12, 324*8))
    for i in range(96):
        im = Image.frombytes("RGB", (576, 324), raw[i*stride:(i+1)*stride])
        sheet.paste(im, ((i % 12)*576, (i//12)*324))
    out = BytesIO()
    sheet.save(out, "JPEG", quality=96, subsampling=0)
    save(sequence, out.getvalue())


def plate(rec):
    key, url = rec["plate"], rec["public_media"]
    if not key.isalnum():
        raise ValueError("Unexpected exposure name")
    still = Path("files", key + ".jpg")
    motion = ASSETS / f"{key}-sequence.jpg" if "sequence" in rec else None
    if not still.exists() or (motion and not motion.exists()):
        if url.endswith(".mp4"):
            video(fetch(url, 12_000_000 if motion else 1_800_000), still, motion, key)
        else:
            if key == "d0":
                url += "?w=960"
            elif "images.ctfassets.net/" in url and key != "i0":
                url += "?w=850&fm=jpg&q=89"
            save(still, encode_image(fetch(url), key))
    with Image.open(still) as image:
        image.verify()
    if motion:
        with Image.open(motion) as sheet:
            if sheet.size != (6912, 2592):
                raise ValueError(f"Unexpected dimensions in {motion}")
            sheet.verify()
    # JPEG encoders, FFmpeg builds and CDN transcodes can produce different bytes.
    for path, field in [(still, "prepared_frame_sha256"), (motion, "sequence_sha256")]:
        if path and sha256(path.read_bytes()).hexdigest() != rec[field]:
            print(f"Local encoding differs from the reference: {path}", flush=True)


def plates():
    Path("files").mkdir(exist_ok=True)
    records = json.loads(Path("sources.json").read_text("utf8"))
    jobs = {r["plate"]: (plate, r) for r in records}
    jobs["Blossom reference"] = (checked, Path("proofs/reference.svg"), REFERENCE, REF_HASH)
    batch(jobs, 3)
