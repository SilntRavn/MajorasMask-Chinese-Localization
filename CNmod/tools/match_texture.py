from pathlib import Path
import sys

import numpy as np
from PIL import Image


source = Image.open(sys.argv[1]).convert("RGBA")
source_pixels = np.asarray(source, dtype=np.float32)
source_mask = source_pixels[:, :, 3] > 20
source_ratio = source.width / source.height
results = []

for path in Path(sys.argv[2]).rglob("*.dds"):
    try:
        image = Image.open(path).convert("RGBA")
    except Exception:
        continue
    ratio = image.width / image.height
    if ratio < source_ratio * 0.6 or ratio > source_ratio * 1.7:
        continue
    resized = np.asarray(image.resize(source.size, Image.Resampling.LANCZOS), dtype=np.float32)
    score = np.mean(np.abs(resized[:, :, 3] - source_pixels[:, :, 3])) / 255.0
    if source_mask.any():
        score += np.mean(np.abs(resized[:, :, 0][source_mask] - source_pixels[:, :, 0][source_mask])) / 255.0
    results.append((score, str(path), (image.width, image.height)))

for score, path, size in sorted(results)[:20]:
    print(f"{score:.6f}\t{size[0]}x{size[1]}\t{path}")
