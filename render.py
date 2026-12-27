#!/usr/bin/env python3
"""Render a respectful, non-graphic illustrated account of the 2018 Palu disaster.
Creates 2,400 numbered JPEG frames (40s at 60fps), MP4, and ZIP storyboard."""
import math, subprocess, shutil, zipfile, json
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).parent
W,H,FPS,DURATION=540,960,60,40
TOTAL=FPS*DURATION
OUT=ROOT/"output"; FRAMES=ROOT/"work"/"frames"
INK=(24,34,48)
SCENES=[
 ("Palu sebelum bencana","Coastal Palu Bay, peaceful afternoon, fishing boats and green hills."),
 ("Gempa bumi","Buildings and palm trees gently shaking; people notice the tremor."),
 ("Peringatan alam","The sea withdraws unusually; residents look toward the shore."),
 ("Gelombang tsunami","A large distant wave approaches the coastline; no people or injuries shown."),
 ("Evakuasi","Residents move together toward higher ground, following safe routes."),
 ("Dampak dan bantuan","Wide view of damaged coastal buildings; emergency teams arrive to help."),
 ("Pencarian dan pertolongan","Rescue workers provide water, blankets and first aid in a safe area."),
 ("Pemulihan","Community rebuilds, supports one another, and remembers the victims.")
]
def mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
def draw_frame(n):
 t=n/FPS; si=min(7,int(t/5)); local=t-si*5; u=local/5
 im=Image.new("RGB",(W,H)); pix=im.load()
 top=(95,174,220); bot=(244,190,130) if si<4 else (102,146,164)
 for y in range(H):
  c=mix(top,bot,y/H)
  for x in range(W): pix[x,y]=c
 d=ImageDraw.Draw(im)
 # distant green hills
 d.polygon([(0,470),(80,350),(160,430),(265,320),(380,440),(470,345),(540,430),(540,650),(0,650)],fill=(65,117,95))
 # bay and shoreline
 sea_y=570
 d.rectangle((0,sea_y,W,H),fill=(40,126,166))
 for k in range(8):
  yy=sea_y+35+k*48
  d.arc((-80+k*12,yy-18,620-k*8,yy+25),0,180,fill=(160,215,220),width=3)
 # shoreline / city
 d.polygon([(0,610),(540,580),(540,690),(0,710)],fill=(205,181,139))
 shake=0
 if si==1: shake=math.sin(n*1.7)*9*(1-u)
 if si in (0,1,2,5,6,7):
  for j in range(5):
   x=25+j*108+shake; base=610+(j%2)*18
   height=105+(j*29)%100
   color=(221,211,190) if si!=5 else (157,150,139)
   d.rectangle((x,base-height,x+62,base),fill=color,outline=INK,width=3)
   for wx in range(int(x+10),int(x+55),18):
    for wy in range(int(base-height+14),int(base-15),24):
     d.rectangle((wx,wy,wx+8,wy+11),fill=(82,128,151))
   if si==5 and j%2==0:
    d.line((x,base-height,x+30,base-height+25,x+62,base-height+5),fill=(95,77,67),width=5)
 # palms
 for x in (18,510):
  d.line((x,620,x+(-8 if x>200 else 8),470),fill=(100,76,49),width=9)
  cx=x+(-8 if x>200 else 8); cy=470
  for ang in (-2.8,-2.1,-1.4,-.7,.2):
   ex=cx+math.cos(ang)*62; ey=cy+math.sin(ang)*50
   d.line((cx,cy,ex,ey),fill=(43,111,69),width=10)
 # boats
 if si in (0,1,2,3):
  bx=95+int(math.sin(n*.06)*18)
  d.polygon([(bx,585),(bx+95,585),(bx+75,610),(bx+18,610)],fill=(92,57,42))
  d.line((bx+45,585,bx+45,520),fill=INK,width=3)
  d.polygon([(bx+47,524),(bx+47,578),(bx+85,578)],fill=(247,235,207))
 # event-specific visual language
 if si==1:
  for j in range(7):
   x=(j*83+int(n*3))%W
   d.arc((x,330,x+70,410),0,180,fill=(255,245,180),width=4)
 if si==2:
  d.rectangle((0,sea_y, W,sea_y+95),fill=(189,164,125))
  d.text((30,750),"",fill="white")
 if si==3:
  wave_y=int(650-180*u)
  d.polygon([(0,wave_y+60),(80,wave_y+5),(160,wave_y+30),(250,wave_y-45),(360,wave_y+5),(450,wave_y-20),(540,wave_y+30),(540,790),(0,790)],fill=(24,104,153))
  for j in range(20):
   x=(j*37+n*2)%W; y=wave_y+30+(j%4)*26
   d.ellipse((x,y,x+18,y+8),fill=(190,226,226))
 if si in (4,6):
  # simplified evacuee/responder silhouettes, non-graphic
  for j in range(7):
   x=35+j*75+int(u*22); y=650+(j%2)*24
   d.ellipse((x,y-45,x+24,y-21),fill=(74,57,49))
   d.line((x+12,y-20,x+12,y+30),fill=(55,65,78),width=10)
   d.line((x+12,y,x-2,y+20),fill=(55,65,78),width=7)
   d.line((x+12,y,x+29,y+15),fill=(55,65,78),width=7)
 if si==5:
  # aid tent
  d.polygon([(365,630),(435,540),(510,630)],fill=(235,235,215),outline=INK)
  d.line((435,540,435,630),fill=(90,110,115),width=4)
 if si==6:
  d.rectangle((30,735,510,810),fill=(225,225,208))
  d.rectangle((55,755,120,810),fill=(60,137,155))
  d.rectangle((145,755,210,810),fill=(60,137,155))
 if si==7:
  for j in range(6):
   x=35+j*90
   d.rectangle((x,585,x+52,650),fill=(181,142,98),outline=INK,width=2)
   d.polygon([(x-8,585),(x+26,550),(x+60,585)],fill=(112,83,57))
   d.ellipse((x+18,565,x+35,582),fill=(63,128,72))
 # gentle camera drift and consistent subtle vignette-like border
 d.rectangle((8,8,W-9,H-9),outline=(255,255,255),width=3)
 return im
def main():
 if not shutil.which("ffmpeg"): raise RuntimeError("FFmpeg missing")
 OUT.mkdir(exist_ok=True); FRAMES.mkdir(parents=True,exist_ok=True)
 # Rebuild clean frame directory
 for p in FRAMES.glob("*.jpg"): p.unlink()
 for n in range(TOTAL):
  im=draw_frame(n)
  im.save(FRAMES/f"frame_{n+1:04d}.jpg",quality=88,optimize=True)
  if (n+1)%300==0: print(f"frames {n+1}/{TOTAL}",flush=True)
 mp4=OUT/"palu-tsunami_40s_60fps_9x16.mp4"
 subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",str(FRAMES/"frame_%04d.jpg"),"-vf","scale=1080:1920:flags=lanczos","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r",str(FPS),"-movflags","+faststart",str(mp4)],check=True)
 zpath=OUT/"palu-tsunami_storyboard_2400_frames.zip"
 with zipfile.ZipFile(zpath,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for p in sorted(FRAMES.glob("*.jpg")): z.write(p,"frames/"+p.name)
  meta={"title":"Gempa dan Tsunami Palu 2018","duration_seconds":40,"fps":60,"frame_count":TOTAL,"resolution":"540x960 JPG frames; MP4 1080x1920","style":"illustrative, non-graphic educational reconstruction","scenes":[{"time":f"{i*5:02d}-{(i+1)*5:02d}s","title":x[0],"description":x[1]} for i,x in enumerate(SCENES)]}
  z.writestr("storyboard.json",json.dumps(meta,ensure_ascii=False,indent=2))
 print(f"VIDEO={mp4} ZIP={zpath} FRAMES={TOTAL} FPS={FPS} DURATION={DURATION}",flush=True)
if __name__=="__main__": main()
