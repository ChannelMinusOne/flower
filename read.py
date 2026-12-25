"""Reads the language model out of flower.jpg.

    pip install numpy pillow
    python read.py flower.jpg

Writes weights.bin (638,976 little-endian 32-bit floats) and model.json (alphabet and list of matrices)."""
import hashlib, json, sys, zlib
import numpy as np
from PIL import Image

PLACES = [(0,3,3),(2,2,3),(3,1,3),(4,0,3),(1,3,3),(0,4,2),(2,3,2),(3,2,2),(4,1,2),(5,0,2),(1,4,2),(3,3,2),(4,2,2),(5,1,2),(0,5,2),(2,4,2),(0,6,2),(3,4,2),(6,0,2),
          (1,5,1),(1,7,1),(2,5,1),(2,7,1),(4,3,1),(5,2,1),(0,7,1),(1,6,1),(3,7,1),(5,3,1),(6,1,1)]  # row, column, bits
QUANT = np.array([[5,3,3,5,7,12,15,18],[4,4,4,6,8,17,18,17],[4,4,5,7,12,17,21,17],[4,5,7,9,15,26,24,19],[5,7,11,17,20,33,31,23],[7,11,17,19,24,31,34,28],[15,19,23,26,31,36,36,30],[22,28,29,29,34,30,31,30]])
COUNT = 638976

Image.MAX_IMAGE_PIXELS = None
picture = Image.open(sys.argv[1])
if picture.size != (4096, 4096): sys.exit(f"This copy is {picture.size[0]} x {picture.size[1]}. The model only survives at 4096 x 4096.")
rgb = np.asarray(picture.convert("RGB"), np.float32)
light = rgb @ np.array([.299, .587, .114], np.float32) - 128
cosines = np.array([[((1 if u else .5) / 4) ** .5 * np.cos((2 * x + 1) * u * np.pi / 16) for x in range(8)] for u in range(8)], np.float32)
blocks = light.reshape(512, 8, 512, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)
values = np.rint(cosines @ blocks @ cosines.T / QUANT).astype(int)
bits = np.stack([values[:, r, c] >> b - 1 - i & 1 for r, c, b in PLACES for i in range(b)], 1)
grain = np.packbits(bits.astype(np.uint8).reshape(-1)).tobytes()
plain = zlib.decompress(grain[4:4 + int.from_bytes(grain[:4], "big")], -15)
weights = np.frombuffer(plain[:4 * COUNT], np.uint8).reshape(4, COUNT).T.tobytes()

print("SHA-256", hashlib.sha256(weights).hexdigest())
open("weights.bin", "wb").write(weights)
json.dump(json.loads(plain[4 * COUNT:]), open("model.json", "w", encoding="utf-8"), ensure_ascii=False)
