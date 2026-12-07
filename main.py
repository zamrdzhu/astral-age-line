"""Hand in the entry's keyframes sheet.

Copies keyframes.jpg (the 8-still sheet of video.mp4, sitting next to
this file) to <MAKEFUN_OUTPUT_DIR>/entry.png (default /output) and
prints the output path. The output keeps the .png name the gate
expects even though the sheet itself is a JPEG; the gate accepts
either format. Standard library only.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "keyframes.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
