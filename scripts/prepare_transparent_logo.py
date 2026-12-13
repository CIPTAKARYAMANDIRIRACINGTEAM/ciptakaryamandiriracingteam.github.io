"""Create a faithful transparent logo from the original JPG; never redraw it."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops, ImageOps
import subprocess
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/"assets/ckmrt-logo.jpg"
dst=ROOT/"assets/ckmrt-logo-transparent.png"
rgb=Image.open(src).convert("RGB")
w,h=rgb.size
# Flood-fill only near-black connected to the exterior. Enclosed black logo
# details remain opaque. Work in the source's own pixel coordinates.
r,g,b=rgb.split()
maximum=ImageChops.lighter(ImageChops.lighter(r,g),b)
mask=maximum.point(lambda p:255 if p<=32 else 0)
mask=ImageOps.expand(mask,border=1,fill=255)
ImageDraw.floodfill(mask,(0,0),128)
mask=mask.crop((1,1,w+1,h+1))
alpha=mask.point(lambda p:0 if p==128 else 255)
box=alpha.getbbox()
if not box: raise RuntimeError("Empty logo mask")
x0,y0,x1,y1=box
if not (0.35*w<x1-x0<0.85*w and 0.25*h<y1-y0<0.8*h):
 raise RuntimeError(f"Unexpected logo extent {box}; original left unchanged")
rgba=rgb.convert("RGBA");rgba.putalpha(alpha)
logo=ImageOps.expand(rgba.crop(box),border=8,fill=(0,0,0,0))
logo.save(dst,optimize=True)
lw,lh=logo.size
assert logo.getpixel((0,0))[3]==0
assert logo.getchannel("A").getextrema()==(0,255)
# Exact original RGB pixels for every fully opaque output pixel.
assert ImageChops.difference(logo.crop((8,8,lw-8,lh-8)).convert("RGB"),rgb.crop(box)).getbbox() is None
builder=ROOT/"scripts/build_site.mjs"
s=builder.read_text()
s=s.replace('v="3.4.1"','v="3.4.2"')
s=s.replace('src="/assets/ckmrt-logo.jpg" alt="Logo CKMRT" width="2100" height="1181"',f'src="/assets/ckmrt-logo-transparent.png" alt="Logo CKMRT" width="{lw}" height="{lh}"')
s=s.replace('src="/assets/ckmrt-logo.jpg" alt="Logo asli CKMRT" width="2100" height="1181"',f'src="/assets/ckmrt-logo-transparent.png" alt="Logo asli CKMRT" width="{lw}" height="{lh}"')
builder.write_text(s)
css=ROOT/"style.css"
s=css.read_text()
marker="/* Transparent original logo — no forced crop or screen blending. */"
if marker not in s:
 s+="\n"+marker+"""
.brand-crop{mix-blend-mode:normal;overflow:visible}
.brand-crop img{position:static;display:block;width:100%;height:100%;max-width:100%;object-fit:contain;transform:none}
.logo-stage{mix-blend-mode:normal;overflow:visible;inset:8% 6% 12%}
.hero-logo{position:absolute;left:50%;top:50%;width:100%;height:100%;max-width:100%;object-fit:contain;translate:-50% -50%}
@media(max-width:900px){.hero-art .logo-stage{inset:6% 4% 10%}.hero-art .hero-logo{width:100%;height:100%}}
"""
 css.write_text(s)
check=ROOT/"scripts/check_site.py"
s=check.read_text().replace('{"3.4.1"}','{"3.4.2"}')
s=s.replace('assert "/assets/ckmrt-logo.jpg" in content, path','assert "/assets/ckmrt-logo-transparent.png" in content, path')
check.write_text(s)
test=ROOT/"scripts/test_browser.py"
s=test.read_text().replace("header img[src='/assets/ckmrt-logo.jpg']","header img[src='/assets/ckmrt-logo-transparent.png']")
s=s.replace('assert img["w"]*.54 <= logo["w"]+1 and img["h"]*.45 <= logo["h"]+1','assert img["w"] <= logo["w"]+1 and img["h"] <= logo["h"]+1')
test.write_text(s)
subprocess.run(["node","scripts/build_site.mjs"],cwd=ROOT,check=True)
print(f"Original {w}x{h}; transparent crop {lw}x{lh}; original RGB verified.")
