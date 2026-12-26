#!/usr/bin/env python3
"""ReachMora-inspired portrait cartoon renderer; final canvas 1080x1920."""
import json, math, subprocess, shutil, requests
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).parent; W,H,FPS=720,1280,24; BACKS={}

def F(n,b=False):
 p='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if b else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 return ImageFont.truetype(p,n) if Path(p).exists() else ImageFont.load_default()
INK=(25,22,27,255); CREAM=(249,241,220,255)
def box(d,b,r,c): d.rounded_rectangle(b,radius=r,fill=c,outline=INK,width=6)
def label(d,text,y=65):
 box(d,(42,y,678,y+82),18,(12,15,28,225)); f=F(26,True); bb=d.textbbox((0,0),text,font=f,stroke_width=1); d.text(((W-(bb[2]-bb[0]))/2,y+23),text,font=f,fill=CREAM,stroke_width=1,stroke_fill=INK)
def boy(d,x,y,s=1,face='worried',adult=False):
 skin=(177,112,77,255); shirt=(47,132,132,255) if not adult else (55,99,123,255)
 def B(a,b,c,e): return (int(x+a*s),int(y+b*s),int(x+c*s),int(y+e*s))
 d.rounded_rectangle(B(-22,52,22,125),radius=8,fill=skin,outline=INK,width=5)
 d.rounded_rectangle(B(-29,115,-2,131),radius=5,fill=(65,45,37,255),outline=INK,width=4); d.rounded_rectangle(B(2,115,30,131),radius=5,fill=(65,45,37,255),outline=INK,width=4)
 box(d,B(-34,35,34,82),10,(104,70,54,255)); box(d,B(-37,-58,37,48),13,shirt)
 d.rectangle(B(-22,22,-7,38),fill=(191,157,106,255),outline=INK,width=3)
 d.line((x-31*s,y-40*s,x-53*s,y+25*s),fill=skin,width=max(6,int(13*s))); d.line((x+31*s,y-40*s,x+53*s,y+25*s),fill=skin,width=max(6,int(13*s)))
 d.ellipse(B(-40,-143,40,-61),fill=skin,outline=INK,width=6)
 d.polygon([(x-40*s,y-104*s),(x-42*s,y-145*s),(x-19*s,y-133*s),(x-5*s,y-153*s),(x+12*s,y-132*s),(x+31*s,y-146*s),(x+42*s,y-105*s),(x+15*s,y-117*s),(x-8*s,y-119*s)],fill=(27,24,25,255),outline=INK)
 for ex in (-15,15): d.ellipse((x+(ex-3)*s,y-113*s,x+(ex+3)*s,y-103*s),fill=INK)
 if face=='happy': d.arc(B(-12,-101,12,-81),0,180,fill=INK,width=3)
 elif face=='sad': d.arc(B(-12,-96,12,-77),190,350,fill=INK,width=3)
 else: d.line((x-7*s,y-88*s,x+7*s,y-88*s),fill=INK,width=3)
def mother(d,x,y,well=False):
 box(d,(x-65,y-12,x+65,y+95),20,(124,87,125,255) if not well else (121,150,110,255))
 d.ellipse((x-50,y-128,x+50,y-30),fill=(196,137,103,255),outline=INK,width=6)
 d.pieslice((x-54,y-139,x+54,y-35),180,360,fill=(48,32,33,255),outline=INK,width=5)
 d.ellipse((x-19,y-91,x-12,y-83),fill=INK); d.ellipse((x+12,y-91,x+19,y-83),fill=INK)
 d.arc((x-12,y-82,x+12,y-63),5,170,fill=INK,width=3)
def oldman(d,x,y):
 box(d,(x-65,y-40,x+65,y+125),22,(68,55,81,255))
 d.ellipse((x-51,y-160,x+51,y-55),fill=(194,146,110,255),outline=INK,width=6)
 d.arc((x-57,y-170,x+57,y-60),180,360,fill=(47,33,34,255),width=15)
 d.ellipse((x-21,y-113,x-14,y-106),fill=INK); d.ellipse((x+14,y-113,x+21,y-106),fill=INK)
 d.arc((x-13,y-99,x+13,y-77),0,180,fill=INK,width=3)
def glass(d,x,y,s=1,fade=1):
 d.ellipse((x-85*s,y-110*s,x+85*s,y+110*s),fill=(255,185,67,int(28*fade)))
 pts=[(x-38*s,y-84*s),(x+38*s,y-84*s),(x+8*s,y),(x+38*s,y+84*s),(x-38*s,y+84*s),(x-8*s,y)]
 d.polygon(pts,fill=(255,225,153,240),outline=INK); d.line(pts+[pts[0]],fill=INK,width=max(3,int(5*s)),joint='curve')
 d.rounded_rectangle((x-50*s,y-96*s,x+50*s,y-82*s),5,fill=(127,83,44,255),outline=INK,width=3)
 d.rounded_rectangle((x-50*s,y+82*s,x+50*s,y+96*s),5,fill=(127,83,44,255),outline=INK,width=3)
def frame(scene,t,local,dur):
 cols=[((29,42,67),(8,13,28)),((48,39,58),(13,17,33)),((24,50,67),(7,17,32)),((50,36,58),(13,15,31)),((34,39,68),(9,13,32)),((43,57,59),(13,24,33))]
 top,bot=cols[scene]
 if scene not in BACKS:
  base=Image.new('RGB',(W,H)); bd=ImageDraw.Draw(base)
  for yy in range(H):
   q=yy/(H-1); col=tuple(int(top[k]*(1-q)+bot[k]*q) for k in range(3))
   bd.line((0,yy,W,yy),fill=col)
  BACKS[scene]=base
 im=BACKS[scene].copy()
 d=ImageDraw.Draw(im,'RGBA'); bob=math.sin(local*3)*5
 if scene in (0,1,5):
  d.rectangle((0,880,W,H),fill=(43,37,47,255))
  for yy in (260,490,720): d.line((0,yy,W,yy),fill=(103,78,72,150),width=5)
  box(d,(480,220,660,650),10,(16,32,51,255)); d.line((570,220,570,650),fill=(112,145,163,200),width=5); d.line((480,430,660,430),fill=(112,145,163,200),width=5)
  box(d,(42,770,678,1030),22,(72,56,65,255))
  if scene==0: mother(d,535,865,False); boy(d,240,910+bob,1.0)
  elif scene==1:
   mother(d,545,865,False); boy(d,385,910+bob,1.0,'sad')
   box(d,(55,500,215,740),16,(129,91,62,255)); d.ellipse((65,485,205,535),fill=(188,148,103,255),outline=INK,width=5)
   d.text((83,610),'KOSONG',font=F(20,True),fill=CREAM)
   box(d,(395,530,660,620),10,(243,231,201,255)); d.text((420,562),'TAGIHAN OBAT',font=F(20,True),fill=(93,51,50,255))
  else:
   mother(d,555,865,True); boy(d,270,920+bob,1.0,'happy')
   d.ellipse((320,950,405,1035),fill=(180,125,93,255),outline=INK,width=5)
   glass(d,360,450,.58,max(.08,1-local/dur))
 elif scene==2:
  d.rectangle((0,930,W,H),fill=(25,31,47,255)); box(d,(90,300,630,960),25,(45,39,54,255))
  box(d,(160,430,560,930),12,(14,19,34,255)); d.rectangle((190,360,530,435),fill=(170,112,56,255),outline=INK,width=6)
  d.text((230,385),'TOKO ANTIK',font=F(24,True),fill=CREAM)
  d.ellipse((190,470,530,850),fill=(255,172,64,28)); boy(d,360,1060+bob,1.08)
  for i in range(12):
   xx=(i*61+int(local*50))%W; yy=(i*103+int(local*160))%H; d.line((xx,yy,xx-13,yy+45),fill=(141,184,211,150),width=3)
 elif scene==3:
  d.rectangle((0,920,W,H),fill=(37,30,44,255)); box(d,(45,850,675,1080),18,(105,69,49,255)); oldman(d,550,790); boy(d,190,930+bob,.92)
  glass(d,360,600,.82); box(d,(275,1010,450,1080),8,(239,226,194,255)); d.text((302,1032),'KONTRAK',font=F(20,True),fill=(74,49,42,255))
 elif scene==4:
  d.ellipse((120,280,600,760),fill=(255,194,85,34)); boy(d,220,980+bob,.9,'sad'); boy(d,510,890,1.25,'happy',True); glass(d,360,480,1.0,max(.12,1-local/dur))
  box(d,(85,1050,635,1145),14,(242,231,204,255)); d.text((125,1083),'MASA DEPAN DITUKAR',font=F(25,True),fill=(70,45,45,255))
  for i in range(16):
   xx=360+math.sin(i*2+local*2)*125; yy=480+math.cos(i*3+local*2)*170; d.ellipse((xx-4,yy-4,xx+4,yy+4),fill=(255,214,112,220))
 titles=['MALAM PENUH HUJAN','OBAT UNTUK IBU','TOKO MISTERIUS','TUKAR MASA DEPAN','HARGA SEBUAH HARAPAN','KELUARGA SELAMAT']
 label(d,titles[scene]); return im
def main():
 cfg=json.loads((R/'project.json').read_text()); url=cfg['audio_url']
 for b in ('ffmpeg','ffprobe'):
  if not shutil.which(b): raise RuntimeError(b+' missing')
 (R/'work').mkdir(exist_ok=True); (R/'output').mkdir(exist_ok=True)
 audio=R/'work/narration.mp3'; res=requests.get(url,timeout=120); res.raise_for_status(); audio.write_bytes(res.content)
 duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(audio)],text=True).strip())
 raw=R/'work/video.mp4'; cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(raw)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE); total=math.ceil(duration*FPS)
 for n in range(total):
  t=n/FPS; scene=min(5,int(t/duration*6)); local=t-duration*scene/6
  proc.stdin.write(frame(scene,t,local,duration/6).tobytes())
  if n%120==0: print(f'frames {n}/{total}',flush=True)
 proc.stdin.close()
 if proc.wait(): raise RuntimeError('video render failed')
 out=R/'output/bocah-menjual-masa-depan_9x16.mp4'
 subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-i',str(audio),'-vf','scale=1080:1920:flags=lanczos','-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(out)],check=True)
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)],text=True)); v=next(s for s in info['streams'] if s['codec_type']=='video')
 print(f'OUTPUT={out} WIDTH={v["width"]} HEIGHT={v["height"]} DURATION={info["format"]["duration"]}',flush=True)
if __name__=='__main__': main()
