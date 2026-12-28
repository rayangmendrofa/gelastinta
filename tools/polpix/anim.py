"""Export every sketch as a looping GIF at native pixel size (12 frames, 160 ms)."""
import os, sketch, sketch2
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gif'); os.makedirs(OUT, exist_ok=True)
NAMES = ['crane', 'piano', 'coffee', 'sudoku', 'launch', 'starman', 'board']
SETS = [(n, f[3]) for n, f in zip(NAMES, sketch.SKETCHES)] + \
       [(n, f[3]) for n, f in zip(['flybrain', 'handsigns', 'fortune', 'noise', 'voyager', 'riemann', 'roadster', 'crowd', 'farm'], sketch2.SKETCHES)]
for name, fn in SETS:
    frames = []
    for t in range(12):
        sketch.T = t
        frames.append(fn().convert('RGB').quantize(colors=128, method=Image.MEDIANCUT, dither=Image.Dither.NONE))
    frames[0].save(os.path.join(OUT, name + '.gif'), save_all=True, append_images=frames[1:], duration=160, loop=0, disposal=1, optimize=False)
    print(name, os.path.getsize(os.path.join(OUT, name + '.gif')))
# preview strip of frame 0 and 6 for each, 3x
prev = []
for name, fn in SETS:
    for t in (0, 6):
        sketch.T = t; prev.append(fn().convert('RGB'))
