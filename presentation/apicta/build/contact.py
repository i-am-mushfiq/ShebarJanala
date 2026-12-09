import sys, glob, os, re
from PIL import Image, ImageDraw
src, out, per = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6
os.makedirs(out, exist_ok=True)
files = sorted(glob.glob(os.path.join(src, 'slide-*.png')), key=lambda f: int(re.search(r'(\d+)\.png$', f).group(1)))
W = 720
for k in range(0, len(files), per):
    ims = [Image.open(f).convert('RGB') for f in files[k:k+per]]
    ims = [im.resize((W, int(W*im.size[1]/im.size[0]))) for im in ims]
    h = ims[0].size[1]; cols = 2; rows = (len(ims)+1)//2
    sheet = Image.new('RGB', (cols*W + 10, rows*(h+10)), (90, 90, 90))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols)*(W+10), (i//cols)*(h+10)))
    sheet.save(os.path.join(out, f'sheet-{k//per+1:02d}.jpg'), quality=82)
print('sheets', (len(files)+per-1)//per)
