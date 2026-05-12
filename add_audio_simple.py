#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BioAgent Demo Video - WITH AUDIO (Simple & Reliable)
"""

import os, sys, subprocess, shutil

OUTPUT_DIR = r"d:\openfang\bioagent\output"
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "BioAgent-Demo.mp4")
AUDIO_FILE = os.path.join(OUTPUT_DIR, "narration.mp3")

print("="*60)
print("GENERATING VIDEO WITH CHINESE NARRATION")
print("="*60)

# Step 1: Generate audio if needed
if not os.path.exists(AUDIO_FILE) or os.path.getsize(AUDIO_FILE) < 1000:
    print("\n[1] Generating Chinese narration audio...")
    subprocess.run([sys.executable,'-m','pip','install','edge-tts','--quiet'], capture_output=True)
    
    text = """Hello everyone! I am Yigen Feng from Team BioAgent. Today I present our entry - BioAgent, an autonomous AI agent system for bioinformatics research.
    In bioinformatics research, scientists spend enormous time on literature review, data analysis, and paper writing. BioAgent reduces this workflow from weeks to hours.
    BioAgent contains four core modules. Literature Agent searches databases. Data Analysis Agent performs differential expression. Paper Writing Agent generates academic papers. Experiment Design Agent creates validation plans.
    Let us see a real example. Input: BRCA1 mutations and breast cancer. BioAgent auto-searches 57 papers, identifies 23 genes, discovers 5 pathways, and generates a complete academic paper.
    BioAgent innovation lies in fully applying AI agent technology to scientific workflows, achieving true automated research that is open-source and reproducible.
    Our team consists of Yigen Feng, Zhejun Xu, and Sihan Feng. Thank you BAAI for this platform. Thank you!"""
    
    subprocess.run([sys.executable,'-m','edge_tts','--text',text,
                   '--voice','zh-CN-XiaoxiaoNeural','--write-media',AUDIO_FILE],
                  capture_output=True, timeout=120)
    
    if os.path.exists(AUDIO_FILE):
        print(f"   [OK] Audio: {os.path.getsize(AUDIO_FILE)/1024:.0f} KB")
else:
    print(f"\n[1] Audio exists: {os.path.getsize(AUDIO_FILE)/1024:.0f} KB")

# Step 2: Find ffmpeg binary
ffmpeg_path = None
try:
    import imageio_ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    if not os.path.exists(ffmpeg_path):
        ffmpeg_path = None
except:
    pass

if not ffmpeg_path:
    # Try common locations
    for p in [r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
              r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe"]:
        if os.path.exists(p):
            ffmpeg_path = p
            break

if not ffmpeg_path:
    # Try using imageio's internal ffmpeg
    try:
        import imageio_ffmpeg.binaries as bin_dir
        import imageio_ffmpeg._utils as utils
        ffmpeg_path = utils.get_binary_path("ffmpeg.exe", use_which=False)
        if not os.path.exists(ffmpeg_path):
            ffmpeg_path = None
    except:
        pass

print(f"\n[2] FFmpeg path: {ffmpeg_path or 'NOT FOUND'}")

# Step 3: Check if we have existing video to add audio to
existing_video = None
for candidate in [os.path.join(OUTPUT_DIR,"BioAgent-Demo-Final.mp4"),
                 os.path.join(OUTPUT_DIR,"BioAgent-Demo.mp4")]:
    if os.path.exists(candidate) and os.path.getsize(candidate) > 50000:
        existing_video = candidate
        break

if existing_video and ffmpeg_path and os.path.exists(AUDIO_FILE):
    print(f"\n[3] Adding audio to video...")
    print(f"   Input video: {os.path.basename(existing_video)} ({os.path.getsize(existing_video)/(1024*1024):.2f} MB)")
    print(f"   Audio file: {os.path.basename(AUDIO_FILE)} ({os.path.getsize(AUDIO_FILE)/1024:.0f} KB)")
    
    # Use ffmpeg to add audio stream
    cmd = [
        ffmpeg_path, '-y',
        '-i', existing_video,
        '-i', AUDIO_FILE,
        '-c:v', 'copy',           # Copy video without re-encoding
        '-c:a', 'aac',             # Encode audio as AAC
        '-b:a', '192k',           # Good audio quality
        '-map', '0:v:0',          # Take video from input 0
        '-map', '1:a:0',          # Take audio from input 1
        '-shortest',             # Stop when shortest ends
        FINAL_VIDEO
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    
    if result.returncode == 0 and os.path.exists(FINAL_VIDEO):
        fsize = os.path.getsize(FINAL_VIDEO) / (1024*1024)
        print(f"\n   [SUCCESS] Video with audio created!")
        print(f"   Output: {FINAL_VIDEO}")
        print(f"   Size: {fsize:.2f} MB")
        
        # Quick verification - check file size increased
        orig_size = os.path.getsize(existing_video) / (1024*1024)
        if fsize > orig_size + 0.3:  # At least 300KB more (audio size)
            print(f"   [CONFIRMED] File size increased by {(fsize-orig_size):.2f} MB (audio added)")
        
    else:
        print(f"\n   [ERROR] Failed!")
        if result.stderr:
            err = result.stderr[-500:]
            print(f"   Error: {err}")
else:
    print("\n[ERROR] Missing required files:")
    print(f"   FFmpeg: {'Found' if ffmpeg_path else 'MISSING'}")
    print(f"   Video: {'Found' if existing_video else 'MISSING'}")
    print(f"   Audio: {'Found' if os.path.exists(AUDIO_FILE) else 'MISSING'}")

# Step 4: Final verification
print("\n" + "="*60)
if os.path.exists(FINAL_VIDEO):
    fsize = os.path.getsize(FINAL_VIDEO) / (1024*1024)
    print(f"FINAL OUTPUT: {FINAL_VIDEO}")
    print(f"SIZE: {fsize:.2f} MB")
    
    # Simple duration check using ffprobe if available
    if ffmpeg_path:
        probe = ffmpeg_path.replace('ffmpeg','ffprobe')
        if os.path.exists(probe):
            dur_cmd = [probe, '-v', 'error', '-show_entries', 
                      'format=duration', '-of', 
                      'default=noprint_wrappers=1:nokey=1',
                      FINAL_VIDEO]
            dur_res = subprocess.run(dur_cmd, capture_output=True, text=True, timeout=10)
            if dur_res.returncode == 0:
                try:
                    secs = float(dur_res.stdout.strip())
                    print(f"DURATION: {secs:.1f}s ({secs/60:.1f}min)")
                except:
                    pass
            
            # Stream count check
            strm_cmd = [probe, '-v', 'error', '-show_entries',
                       'stream=codec_type', '-of', 
                       'default=noprint_wrappers=1:nokey=1',
                       FINAL_VIDEO]
            strm_res = subprocess.run(strm_cmd, capture_output=True, text=True, timeout=10)
            if strm_res.returncode == 0:
                streams = strm_res.stdout.strip().split('\n')
                vcount = sum(1 for s in streams if s == 'video')
                acount = sum(1 for s in streams if s == 'audio')
                print(f"STREAMS: {vcount} video + {acount} audio")
                
                if acount > 0:
                    print("\n[OK] VIDEO HAS SOUND!")
                else:
                    print("\n[WARN] No audio detected")
    
    print("="*60)
else:
    print("[FAILED] Video not created")
    print("="*60)