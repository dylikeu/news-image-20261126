#!/usr/bin/env python3
"""Copy the pre-rendered front page to the output path.

The image is rendered by render.py and committed as news.png; this
program only copies it, so both runs write the same bytes.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "news.png")
OUTDIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

os.makedirs(OUTDIR, exist_ok=True)
shutil.copyfile(SRC, os.path.join(OUTDIR, "entry.png"))
print("wrote", os.path.join(OUTDIR, "entry.png"))
