#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick Video Encoder - Uses imageio to encode frames + audio
"""

import os
import sys
import imageio.v3 as iio
import numpy as np
from PIL import Image

OUTPUT_DIR = r"d:\openfang\bioagent\output"
FRAMES_DIR = os.path.join(OUTPUT_DIR, "frames")
OUTPUT_VIDEO = os.path.join(OUTPUT_DIR, "BioAgent-Demo.mp4")
OUTPUT_AUDIO = os.path.join(OUTPUT_DIR, "narration.mp3")

print("=== ENCODING VIDEO WITH AUDIO ===")
print(f"Frames dir: {FRAMES_DIR}")
print(f"Output: {OUTPUT_VIDEO}")
print(f"Audio: {OUTPUT_AUDIO}")

# Check if frames exist
if not os.path.exists(FRAMES_DIR):
    print("[ERROR] Frames directory not found!")
    sys.exit(1)

frame_files = sorted([f for f in os.listdir(FRAMES_DIR) if f.endswith('.png')])
print(f"Found {len(frame_files)} frames")

if len(frame_files) < 100:
    print("[ERROR] Too few frames!")
    sys.exit(1)

# Method 1: Try using ffmpeg directly via subprocess with full path
print("\n[Method 1] Trying FFmpeg directly...")

# Find ffmpeg in imageio-ffmpeg package
import imageio_ffmpeg
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
print(f"FFmpeg path: {ffmpeg_path}")

if os.path.exists(ffmpeg_path):
    print("FFmpeg found! Encoding...")
    
    # Build ffmpeg command for video with audio
    if os.path.exists(OUTPUT_AUDIO):
        cmd = [
            ffmpeg_path, '-y',
            '-framerate', '24',
            '-i', os.path.join(FRAMES_DIR, 'frame_%06d.png'),
            '-i', OUTPUT_AUDIO,
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '18',
            '-pix_fmt', 'yuv420p',
            '-c:a', 'aac',
            '-b:a', '192k',
            '-shortest',
            OUTPUT_VIDEO
        ]
    else:
        cmd = [
            ffmpeg_path, '-y',
            '-framerate', '24',
            '-i', os.path.join(FRAMES_DIR, 'frame_%06d.png'),
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '18',
            '-pix_fmt', 'yuv420p',
            OUTPUT_VIDEO
        ]
    
    import subprocess
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    
    if result.returncode == 0 and os.path.exists(OUTPUT_VIDEO):
        size_mb = os.path.getsize(OUTPUT_VIDEO) / (1024*1024)
        print(f"\n[SUCCESS] Video created!")
        print(f"File: {OUTPUT_VIDEO}")
        print(f"Size: {size_mb:.2f} MB")
        
        # Verify duration
        verify_cmd = [ffmpeg_path, '-v', 'error', '-show_entries', 
                     'format=duration', '-of', 
                     'default=noprint_wrappers=1:nokey=1', 
                     OUTPUT_VIDEO]
        dur_result = subprocess.run(verify_cmd, capture_output=True, text=True, timeout=10)
        if dur_result.returncode == 0:
            duration = float(dur_result.stdout.strip())
            print(f"Duration: {duration:.1f} seconds")
            
            if duration >= 155:  # Close to 160s
                print("[OK] Duration is CORRECT (~160 seconds)")
            else:
                print(f"[WARN] Duration is only {duration:.1f}s (expected ~160s)")
    else:
        print(f"[ERROR] FFmpeg failed:")
        print(result.stderr[-1000:] if result.stderr else "Unknown error")
        
        # Fallback to imageio
        print("\n[Fallback] Using imageio...")
else:
    print("FFmpeg not found at expected path")

# Method 2: Use imageio as fallback
print("\n[Method 2] Using imageio library...")

try:
    # Read first frame to get metadata
    first_frame = os.path.join(FRAMES_DIR, frame_files[0])
    meta = iio.immeta(first_frame)
    print(f"Frame size: {meta.get('shape', 'unknown')}")
    
    # Limit frames to avoid memory issues (sample every Nth frame)
    MAX_FRAMES = 3840
    SAMPLE_INTERVAL = 1
    
    if len(frame_files) > MAX_FRAMES:
        SAMPLE_INTERVAL = len(frame_files) // MAX_FRAMES
        print(f"Sampling every {SAMPLE_INTERVAL} frames")
    
    # Collect frames
    frames = []
    count = 0
    for i, fname in enumerate(frame_files):
        if i % SAMPLE_INTERVAL == 0:
            fpath = os.path.join(FRAMES_DIR, fname)
            try:
                img = iio.imread(fpath)
                frames.append(img)
                count += 1
                
                if count % 500 == 0:
                    print(f"  Loaded {count} frames...")
                    
            except Exception as e:
                print(f"  Warning: Could not read {fname}: {e}")
    
    print(f"Total frames loaded: {len(frames)}")
    
    if len(frames) > 1:
        # Write video
        print("Encoding video (this may take a while)...")
        iio.imwrite(OUTPUT_VIDEO, frames, fps=24, codec='libx264', quality=9)
        
        if os.path.exists(OUTPUT_VIDEO):
            size_mb = os.path.getsize(OUTPUT_VIDEO) / (1024*1024)
            print(f"\n[SUCCESS] Video created via imageio!")
            print(f"File: {OUTPUT_VIDEO}")
            print(f"Size: {size_mb:.2f} MB")
            print(f"Frames: {len(frames)}")
        else:
            print("[ERROR] Video file not created!")
    else:
        print("[ERROR] Not enough valid frames!")
        
except Exception as e:
    print(f"[ERROR] imageio failed: {e}")
    import traceback
    traceback.print_exc()

# Final check
print("\n" + "="*50)
if os.path.exists(OUTPUT_VIDEO):
    final_size = os.path.getsize(OUTPUT_VIDEO) / (1024*1024)
    print(f"FINAL OUTPUT: {OUTPUT_VIDEO}")
    print(f"SIZE: {final_size:.2f} MB")
    
    # Get duration using ffprobe or estimate
    if os.path.exists(ffmpeg_path):
        probe_cmd = [ffmpeg_path.replace('ffmpeg','ffprobe'), '-v', 'error',
                    '-show_entries', 'format=duration',
                    '-of', 'default=noprint_wrappers=1:nokey=1',
                    OUTPUT_VIDEO]
        try:
            dur = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=10)
            if dur.returncode == 0:
                secs = float(dur.stdout.strip())
                print(f"DURATION: {secs:.1f} seconds ({secs/60:.1f} min)")
        except:
            pass
    
    print("\n[OK] VIDEO GENERATION COMPLETE!")
else:
    print("[FAILED] Video was not created")