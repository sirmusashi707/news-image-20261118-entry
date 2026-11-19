#!/usr/bin/env python3
"""news-image-20261118 entry.

Copies the pre-rendered front-page image (entry.png, in this repository)
to /output/entry.png.

Standard library only, no network access, fully deterministic: the same
input bytes are copied on every run.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    try:
        parent = os.path.dirname(out)
        if parent:
            os.makedirs(parent, exist_ok=True)
        shutil.copyfile(src, out)
    except OSError:
        # /output is not writable here (e.g. a local run outside the
        # sandbox): write next to the repository instead.
        out = os.path.join(here, "output", "entry.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copyfile(src, out)


if __name__ == "__main__":
    main()
