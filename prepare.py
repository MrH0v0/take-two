"""Prepare film stock. The default path is entirely local."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"


def ffmpeg(args, target):
    tmp = target.with_name(target.stem + ".part" + target.suffix)
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-y", *args, tmp], check=True)
    tmp.replace(target)


def stock(source):
    """Lay 1,440 exposures into the 32 by 45 contact sheet, in time order."""
    import cv2
    import numpy as np
    video = cv2.VideoCapture(str(source))
    if not video.isOpened():
        raise ValueError(f"Cannot open the first take at {source}")
    sheet = np.empty((45 * 144, 32 * 256, 3), np.uint8)
    try:
        for index in range(1440):
            ok, frame = video.read()
            if not ok:
                raise ValueError(f"Missing exposure {index} in {source}")
            row, col = divmod(index, 32)
            sheet[144*row:144*(row+1), 256*col:256*(col+1)] = cv2.resize(
                frame, (256, 144), interpolation=cv2.INTER_AREA)
            if index in (1090, 1230, 1430) and frame.shape[1] >= 1280:
                if not cv2.imwrite(str(ASSETS / f"take{index}.png"), frame):
                    raise OSError("Could not write the close-up plate")
        if video.read()[0]:
            raise ValueError("Expected exactly 1,440 exposures")
    finally:
        video.release()
    if not cv2.imwrite(str(ASSETS / "1440.part.png"), sheet, [cv2.IMWRITE_PNG_COMPRESSION, 1]):
        raise OSError("Could not write the contact sheet")
    (ASSETS / "1440.part.png").replace(ASSETS / "1440.png")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--archive", action="store_true", help="Fetch missing archive plates from the publishers")
    mode.add_argument("--studio", action="store_true", help="Switch back to the local glass-flower print")
    cli.add_argument("--instruments", action="store_true", help="Fetch the 87 samples for editing both scores")
    cli.add_argument("--fonts", action="store_true", help="Fetch the typefaces for the optional lettering passes")
    cli.add_argument("--first-take", type=Path, help="Replace contact sheet from a 1,440-frame movie")
    args = cli.parse_args()
    source = args.first_take.resolve() if args.first_take else None
    os.chdir(ROOT)
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        cli.error("Install FFmpeg and ffprobe and put both on PATH")
    Path("proofs").mkdir(exist_ok=True)
    if source or not (ASSETS / "1440.png").exists():
        print("Printing 1,440 frames...", flush=True)
        stock(source or ROOT / "stock/exposures.mp4")
    if not (ASSETS / "pencil-test.png").exists():
        subprocess.run([sys.executable, "drawn.py"], check=True)
    if not (ASSETS / "score.wav").exists():
        ffmpeg(["-i", "stock/again.m4a", "-t", "54", "-ar", "44100", "-c:a", "pcm_s24le"], ASSETS / "score.wav")
    enabled = ASSETS / "archive.enabled"
    if args.studio:
        enabled.unlink(missing_ok=True)
    if args.archive or args.instruments or args.fonts:
        import archive_media as media
        if args.instruments:
            media.instruments()
        if args.fonts or args.archive:
            media.typefaces()
        if args.archive:
            media.plates()
            subprocess.run([sys.executable, "emulsion.py"], check=True)
    print("Ready:", "Archive Cut" if enabled.is_file() else "Studio Print")


if __name__ == "__main__":
    main()
