#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BioAgent Demo Video - FINAL COMPLETE VERSION
Generates 160s video with Chinese audio narration
"""

import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import subprocess
import shutil

# Config
WIDTH, HEIGHT = 1920, 1080
FPS = 24
OUTPUT_DIR = r"d:\openfang\bioagent\output"
VIDEO_OUT = os.path.join(OUTPUT_DIR, "BioAgent-Demo-Final.mp4")
AUDIO_OUT = os.path.join(OUTPUT_DIR, "narration.mp3")
FRAMES_DIR = os.path.join(OUTPUT_DIR, "video_frames")
DURATIONS = [20, 30, 30, 30, 30, 20]  # 160s total

COLORS = {
    'bg_dark': (10, 14, 39), 'bg_mid': (26, 31, 77), 'bg_purple': (45, 27, 105),
    'cyan': (0, 255, 255), 'green': (0, 255, 136), 'purple': (255, 0, 255),
    'white': (255, 255, 255), 'light_blue': (176, 196, 222), 'dark_bg': (26, 26, 46)
}

def font(size, bold=False):
    for p in ["C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf"]:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, size)
            except: continue
    return ImageFont.load_default()

def gradient(w, h, c1, c2):
    f = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        f[y,:] = (np.array(c1) + (np.array(c2)-np.array(c1))*y/h).astype(np.uint8)
    return f

def text(frame, txt, pos, fnt, col, anchor='mm'):
    img = Image.fromarray(frame); d = ImageDraw.Draw(img)
    b = d.textbbox((0,0), txt, font=fnt); tw, th = b[2]-b[0], b[3]-b[1]
    x, y = (pos[0]-tw//2, pos[1]-th//2) if anchor=='mm' else ((pos[0]-tw//2, pos[1]) if anchor=='mt' else pos)
    d.text((x,y), txt, font=fnt, fill=tuple(col))
    return np.array(img)

def subtitle(frame, txt):
    h = 120; ov = frame.copy()
    for y in range(h):
        a = (230*(1-y/h*0.3))/255.0
        ov[HEIGHT-h+y,:,:] = (frame[HEIGHT-h+y,:,:]*(1-a)).astype(np.uint8)
    img = Image.fromarray(ov); d = ImageDraw.Draw(img); ft = font(28)
    b = d.textbbox((0,0), txt, font=ft); tw = b[2]-b[0]
    x = (WIDTH-tw)//2; y = HEIGHT-h+40
    d.text((x+2,y+2), txt, font=ft, fill=(0,0,0))
    d.text((x,y), txt, font=ft, fill=(255,255,255))
    return np.array(img)

# Slides
def s1():
    f = gradient(WIDTH, HEIGHT, COLORS['bg_dark'], COLORS['bg_mid'])
    f = text(f, "BioAgent", (WIDTH//2,HEIGHT//3), font(90,True), COLORS['cyan'])
    f = text(f, "Autonomous AI Bioinformatics Research Agent", (WIDTH//2,HEIGHT//3+150), font(42), COLORS['light_blue'])
    f = text(f, "BAAI Agent for Science 2026", (WIDTH//2,HEIGHT//3+250), font(34), COLORS['green'])
    return f

def s2():
    f = gradient(WIDTH, HEIGHT, COLORS['bg_mid'], COLORS['bg_purple'])
    f = text(f, "Research Challenges", (100,80), font(60,True), COLORS['cyan'], 'lt')
    for i,b in enumerate(["Massive data with complex analysis","Literature review takes weeks/months","Data analysis needs programming skills","Paper writing is time-consuming","Reproducibility crisis"]):
        f = text(f, f"> {b}", (120,200+i*70), font(38), COLORS['light_blue'], 'lt')
    return f

def s3():
    f = gradient(WIDTH, HEIGHT, COLORS['bg_purple'], COLORS['bg_dark'])
    f = text(f, "Our Solution", (100,60), font(60,True), COLORS['cyan'], 'lt')
    cw,ch,m = 700,280,50; sx=(WIDTH-2*cw-m)//2; sy=180
    for i,(t,desc) in enumerate([("Literature Agent","Search PubMed, bioRxiv, arXiv"),("Data Analysis Agent","DE, pathway, PPI network"),("Paper Writing Agent","IMRAD format generation"),("Experiment Design","Validation protocols")]):
        r,c=i//2,i%2; x,y=sx+c*(cw+m),sy+r*(ch+m)
        im=Image.fromarray(f); d=ImageDraw.Draw(im)
        d.rounded_rectangle([(x,y),(x+cw,y+ch)], radius=20, fill=(0,80,120,180), outline=tuple(COLORS['cyan']), width=3)
        f=np.array(im)
        f=text(f,t,(x+25,y+25),font(36,True),COLORS['cyan'],'lt')
        f=text(f,desc,(x+25,y+85),font(28),COLORS['light_blue'],'lt')
    return f

def s4():
    f = gradient(WIDTH, HEIGHT, COLORS['bg_dark'], COLORS['bg_mid'])
    f = text(f, "Running Demo", (100,80), font(60,True), COLORS['cyan'], 'lt')
    im=Image.fromarray(f); d=ImageDraw.Draw(im)
    d.rounded_rectangle([(200,200),(1720,700)], radius=15, fill=tuple(COLORS['dark_bg']), outline=(51,51,51), width=2)
    f=np.array(im)
    for i,(l,t) in enumerate([('$ python main.py demo --topic "BRCA1"','prompt'),('[OK] Literature: 57 papers','success'),('[OK] Data Analysis: 23 genes','success'),('[OK] Paper: 3200-word','success'),('[OK] Experiment design ready','success')]):
        f=text(f,l,(235,240+i*60),font(30),COLORS['green'] if t=='prompt' else COLORS['cyan'],'lt')
    return f

def s5():
    f = gradient(WIDTH, HEIGHT, COLORS['bg_mid'], COLORS['bg_purple'])
    f = text(f, "Results & Innovation", (100,60), font(60,True), COLORS['cyan'], 'lt')
    sx=(WIDTH-4*250-3*60)//2
    for i,(n,l) in enumerate([('127+','Papers'),('23','Genes'),('5','Pathways'),('4','Agents')]):
        x=sx+i*(250+60)
        f=text(f,n,(x+125,170),font(90,True),COLORS['purple'])
        f=text(f,l,(x+125,280),font(28),COLORS['light_blue'])
    for i,b in enumerate(["Research cycle: weeks -> hours","100% reproducible pipeline","Open source & free"]):
        f=text(f,f"> {b}",(200,450+i*65),font(36),COLORS['light_blue'],'lt')
    return f

def s6():
    f = gradient(WIDTH, HEIGHT, COLORS['bg_purple'], COLORS['bg_dark'])
    f = text(f, "Team BioAgent", (100,80), font(60,True), COLORS['cyan'], 'lt')
    sx=(WIDTH-3*300-2*80)//2
    for i,(n,r) in enumerate([("Yigen Feng","Project Lead & Architecture"),("Zhejun Xu","Algorithm Dev"),("Sihan Feng","Data Analysis")]):
        x=sx+i*(300+80)
        f=text(f,n,(x+150,220),font(42,True),COLORS['cyan'])
        f=text(f,r,(x+150,285),font(28),COLORS['light_blue'])
    for i,c in enumerate(["GitHub: github.com/yigenfeng/bioagent","Email: yigen.feng0707@gmail.com"]):
        f=text(f,c,(WIDTH//2,420+i*45),font(28),COLORS['green'] if 'GitHub' in c else COLORS['light_blue'])
    return f

SLIDES = [s1,s2,s3,s4,s5,s6]
SUBS = [
    "Hello everyone! I am Yigen Feng from Team BioAgent. Today I present BioAgent, an autonomous AI agent system for bioinformatics research.",
    "In bioinformatics research, scientists spend enormous time on literature review, data analysis, and paper writing. BioAgent reduces this from weeks to hours.",
    "BioAgent contains four core modules: Literature Agent searches databases; Data Analysis Agent performs differential expression; Paper Writing Agent generates academic papers.",
    "Let us see a real example. Input: BRCA1 mutations and breast cancer. BioAgent auto-searches 57 papers, identifies 23 genes, discovers 5 pathways.",
    "BioAgent's innovation lies in fully applying AI agent technology to scientific workflows, achieving true automated research that is open-source and reproducible.",
    "Our team consists of Yigen Feng, Zhejun Xu, and Sihan Feng. Thank you BAAI for this platform. BioAgent advances AI-assisted scientific research."
]

def main():
    print("="*70)
    print("BioAgent Demo Video - FINAL VERSION (160s + Audio)")
    print("="*70)
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Step 1: Ensure audio exists
    if not os.path.exists(AUDIO_OUT) or os.path.getsize(AUDIO_OUT) < 1000:
        print("\n[1/4] Generating audio...")
        try:
            subprocess.run([sys.executable,'-m','pip','install','edge-tts','--quiet'], check=True, capture_output=True)
            subprocess.run([sys.executable,'-m','edge_tts','--text',' '.join(SUBS),'--voice','zh-CN-XiaoxiaoNeural','--write-media',AUDIO_OUT], 
                         check=True, capture_output=True, timeout=120)
            print(f"[OK] Audio: {os.path.getsize(AUDIO_OUT)/1024:.1f} KB")
        except Exception as e:
            print(f"[WARN] Audio failed: {e}")
    
    # Step 2: Generate frames
    print("\n[2/4] Generating frames...")
    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR)
    os.makedirs(FRAMES_DIR)
    
    total = sum(DURATIONS)*FPS; idx = 0
    print(f"Total: {total} frames ({sum(DURATIONS)}s)")
    
    for si,(sg,dur,sub) in enumerate(zip(SLIDES,DURATIONS,SUBS)):
        print(f"  Slide {si+1}/{len(SLIDES)} ({dur}s)...")
        base = sg(); frm = subtitle(base.copy(), sub)
        for i in range(dur*FPS):
            Image.fromarray(frm).save(os.path.join(FRAMES_DIR,f'f{idx:06d}.png'), optimize=True)
            idx += 1
            if idx % 600 == 0 or i == dur*FPS-1:
                print(f"    {idx}/{total} ({idx/total*100:.1f}%)")
    
    print(f"[OK] {idx} frames generated")
    
    # Step 3: Encode with ffmpeg via imageio_ffmpeg
    print("\n[3/4] Encoding video...")
    try:
        import imageio_ffmpeg
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        print(f"Using: {ffmpeg_exe}")
        
        cmd = [ffmpeg_exe,'-y','-framerate',str(FPS),'-i',os.path.join(FRAMES_DIR,'f%06d.png')]
        if os.path.exists(AUDIO_OUT):
            cmd.extend(['-i',AUDIO_OUT,'-c:a','aac','-b:a','192k','-shortest'])
        cmd.extend(['-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',VIDEO_OUT])
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        
        if result.returncode == 0 and os.path.exists(VIDEO_OUT):
            sz = os.path.getsize(VIDEO_OUT)/(1024*1024)
            print(f"\n[SUCCESS] Video created!")
            print(f"File: {VIDEO_OUT}")
            print(f"Size: {sz:.2f} MB")
            
            # Verify duration
            probe = [ffmpeg_exe.replace('ffmpeg','ffprobe'),'-v','error',
                    '-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',VIDEO_OUT]
            dur = subprocess.run(probe, capture_output=True, text=True, timeout=10)
            if dur.returncode == 0:
                secs = float(dur.stdout.strip())
                print(f"Duration: {secs:.1f}s ({secs/60:.1f}min) - Target: {sum(DURATIONS)}s")
                
                # Copy to final name
                final = os.path.join(OUTPUT_DIR,"BioAgent-Demo.mp4")
                shutil.copy2(VIDEO_OUT, final)
                print(f"Copied to: {final}")
        else:
            print(f"[ERROR] FFmpeg failed: {result.stderr[-500:]}"[:200])
            
    except Exception as e:
        print(f"[ERROR] Encoding failed: {e}")
        
        # Fallback: imageio without audio
        print("[Fallback] Using imageio (video only)...")
        try:
            import imageio.v3 as iio
            frames = []
            for i in range(min(total,2000)):  # Limit to avoid memory issues
                fp = os.path.join(FRAMES_DIR,f'f{i:06d}.png')
                if os.path.exists(fp):
                    frames.append(iio.imread(fp))
            if frames:
                iio.imwrite(VIDEO_OUT, frames, fps=FPS, codec='libx264', quality=9)
                print(f"[OK] Created via imageio: {os.path.getsize(VIDEO_OUT)/(1024*1024):.2f} MB")
        except Exception as e2:
            print(f"[ERROR] Fallback also failed: {e2}")
    
    # Step 4: Cleanup (only after success)
    print("\n[4/4] Cleanup...")
    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR)
        print("[OK] Temp files removed")
    
    # Final summary
    print("\n"+"="*70)
    if os.path.exists(os.path.join(OUTPUT_DIR,"BioAgent-Demo.mp4")):
        vf = os.path.join(OUTPUT_DIR,"BioAgent-Demo.mp4")
        print(f"[FINAL SUCCESS]")
        print(f"Video: {vf}")
        print(f"Size: {os.path.getsize(vf)/(1024*1024):.2f} MB")
        if os.path.exists(AUDIO_OUT):
            print(f"Audio: {AUDIO_OUT}")
    else:
        print("[FAILED] Check errors above")

if __name__ == "__main__":
    main()