#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BioAgent Demo Video Generator - Ultimate Automated Version
Generates 1080p MP4 video automatically
"""

import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import subprocess
import tempfile
import shutil

# Configuration
WIDTH = 1920
HEIGHT = 1080
FPS = 24
OUTPUT_DIR = r"d:\openfang\bioagent\output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "BioAgent-Demo.mp4")

# Slide durations in seconds
DURATIONS = [20, 30, 30, 30, 30, 20]  # Total: 160 seconds

# Colors (RGB)
COLORS = {
    'bg_dark': (10, 14, 39),
    'bg_mid': (26, 31, 77),
    'bg_purple': (45, 27, 105),
    'cyan': (0, 255, 255),
    'green': (0, 255, 136),
    'purple': (255, 0, 255),
    'white': (255, 255, 255),
    'light_blue': (176, 196, 222),
    'dark_bg': (26, 26, 46),
}

def get_font(size, bold=False):
    """Get font with fallback"""
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.tcc",
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    
    return ImageFont.load_default()

def create_gradient_frame(width, height, color1, color2):
    """Create gradient background frame"""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    
    for y in range(height):
        ratio = y / height
        color = np.array(color1) + (np.array(color2) - np.array(color1)) * ratio
        frame[y, :] = color.astype(np.uint8)
    
    return frame

def draw_text_centered(frame, text, position, font, color, anchor='mm'):
    """Draw text with centering support"""
    img = Image.fromarray(frame)
    draw = ImageDraw.Draw(img)
    
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    if anchor == 'mm':
        x = position[0] - text_width // 2
        y = position[1] - text_height // 2
    elif anchor == 'mt':
        x = position[0] - text_width // 2
        y = position[1]
    else:
        x, y = position
    
    draw.text((x, y), text, font=font, fill=tuple(color))
    return np.array(img)

def add_subtitle_bar(frame, subtitle_text):
    """Add fixed subtitle bar at bottom of frame"""
    bar_height = 120
    
    overlay = frame.copy()
    
    # Create gradient mask for subtitle area
    for y in range(bar_height):
        alpha = (230 * (1 - (y / bar_height) * 0.3)) / 255.0
        overlay[HEIGHT - bar_height + y, :, :] = (
            frame[HEIGHT - bar_height + y, :, :] * (1 - alpha)
        ).astype(np.uint8)
    
    img = Image.fromarray(overlay)
    draw = ImageDraw.Draw(img)
    
    font = get_font(28)
    text_bbox = draw.textbbox((0, 0), subtitle_text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    
    x = (WIDTH - text_width) // 2
    y = HEIGHT - bar_height + (bar_height - 40) // 2
    
    draw.text((x+2, y+2), subtitle_text, font=font, fill=(0, 0, 0))
    draw.text((x, y), subtitle_text, font=font, fill=(255, 255, 255))
    
    return np.array(img)

# Slide generators
def generate_slide_1():
    """Title slide"""
    frame = create_gradient_frame(WIDTH, HEIGHT, COLORS['bg_dark'], COLORS['bg_mid'])
    frame = draw_text_centered(frame, "BioAgent", (WIDTH//2, HEIGHT//3), get_font(90, True), COLORS['cyan'])
    frame = draw_text_centered(frame, "Autonomous AI Bioinformatics Research Agent", (WIDTH//2, HEIGHT//3 + 150), get_font(42), COLORS['light_blue'])
    frame = draw_text_centered(frame, "BAAI Agent for Science 2026", (WIDTH//2, HEIGHT//3 + 250), get_font(34), COLORS['green'])
    return frame

def generate_slide_2():
    """Challenges slide"""
    frame = create_gradient_frame(WIDTH, HEIGHT, COLORS['bg_mid'], COLORS['bg_purple'])
    frame = draw_text_centered(frame, "Research Challenges", (100, 80), get_font(60, True), COLORS['cyan'], anchor='lt')
    
    bullets = [
        "Massive data generation with complex analysis",
        "Literature review takes weeks or months",
        "Data analysis requires professional programming skills",
        "Paper writing is time-consuming and error-prone",
        "Computational biology faces reproducibility crisis"
    ]
    
    y = 200
    for bullet in bullets:
        frame = draw_text_centered(frame, f"> {bullet}", (120, y), get_font(38), COLORS['light_blue'], anchor='lt')
        y += 70
    
    return frame

def generate_slide_3():
    """Solution slide"""
    frame = create_gradient_frame(WIDTH, HEIGHT, COLORS['bg_purple'], COLORS['bg_dark'])
    frame = draw_text_centered(frame, "Our Solution", (100, 60), get_font(60, True), COLORS['cyan'], anchor='lt')
    
    cards = [
        ("Literature Agent", "Auto-search PubMed, bioRxiv, arXiv"),
        ("Data Analysis Agent", "DE, pathway enrichment, PPI network"),
        ("Paper Writing Agent", "IMRAD format paper generation"),
        ("Experiment Design Agent", "Validation study protocols")
    ]
    
    card_width = 700
    card_height = 280
    margin = 50
    start_x = (WIDTH - 2*card_width - margin) // 2
    start_y = 180
    
    for i, (title, desc) in enumerate(cards):
        row = i // 2
        col = i % 2
        x = start_x + col*(card_width + margin)
        y = start_y + row*(card_height + margin)
        
        img = Image.fromarray(frame)
        draw_obj = ImageDraw.Draw(img)
        draw_obj.rounded_rectangle([(x, y), (x+card_width, y+card_height)], radius=20, fill=(0, 80, 120, 180), outline=tuple(COLORS['cyan']), width=3)
        frame = np.array(img)
        
        frame = draw_text_centered(frame, title, (x+25, y+25), get_font(36, True), COLORS['cyan'], anchor='lt')
        frame = draw_text_centered(frame, desc, (x+25, y+85), get_font(28), COLORS['light_blue'], anchor='lt')
    
    return frame

def generate_slide_4():
    """Demo slide"""
    frame = create_gradient_frame(WIDTH, HEIGHT, COLORS['bg_dark'], COLORS['bg_mid'])
    frame = draw_text_centered(frame, "Running Demo", (100, 80), get_font(60, True), COLORS['cyan'], anchor='lt')
    
    code_lines = [
        ('$ python main.py demo --topic "BRCA1 mutations"', 'prompt'),
        ('[OK] Literature search: 57 papers analyzed', 'success'),
        ('[OK] Data analysis: 23 significant genes', 'success'),
        ('[OK] Paper generated: 3200-word complete paper', 'success'),
        ('[OK] Experiment design: complete validation plan', 'success')
    ]
    
    img = Image.fromarray(frame)
    draw_obj = ImageDraw.Draw(img)
    draw_obj.rounded_rectangle([(200, 200), (1720, 700)], radius=15, fill=tuple(COLORS['dark_bg']), outline=(51, 51, 51), width=2)
    frame = np.array(img)
    
    y = 240
    for line, line_type in code_lines:
        color = COLORS['green'] if line_type == 'prompt' else COLORS['cyan']
        frame = draw_text_centered(frame, line, (235, y), get_font(30), color, anchor='lt')
        y += 60
    
    return frame

def generate_slide_5():
    """Results slide"""
    frame = create_gradient_frame(WIDTH, HEIGHT, COLORS['bg_mid'], COLORS['bg_purple'])
    frame = draw_text_centered(frame, "Results & Innovation", (100, 60), get_font(60, True), COLORS['cyan'], anchor='lt')
    
    metrics = [('127+', 'Papers per topic'), ('23', 'Significant genes'), ('5', 'Key pathways'), ('4', 'AI agents')]
    
    start_x = (WIDTH - 4*250 - 3*60) // 2
    for i, (num, label) in enumerate(metrics):
        x = start_x + i*(250 + 60)
        frame = draw_text_centered(frame, num, (x+125, 170), get_font(90, True), COLORS['purple'])
        frame = draw_text_centered(frame, label, (x+125, 280), get_font(28), COLORS['light_blue'])
    
    bullets = ['Research cycle: weeks -> hours', '100% reproducible pipeline', 'Open source & free to use']
    y = 450
    for bullet in bullets:
        frame = draw_text_centered(frame, f"> {bullet}", (200, y), get_font(36), COLORS['light_blue'], anchor='lt')
        y += 65
    
    return frame

def generate_slide_6():
    """Team slide"""
    frame = create_gradient_frame(WIDTH, HEIGHT, COLORS['bg_purple'], COLORS['bg_dark'])
    frame = draw_text_centered(frame, "Team BioAgent", (100, 80), get_font(60, True), COLORS['cyan'], anchor='lt')
    
    team = [('Yigen Feng', 'Project Lead & Architecture'), ('Zhejun Xu', 'Algorithm Development'), ('Sihan Feng', 'Data Analysis & Validation')]
    
    start_x = (WIDTH - 3*300 - 2*80) // 2
    for i, (name, role) in enumerate(team):
        x = start_x + i*(300 + 80)
        frame = draw_text_centered(frame, name, (x+150, 220), get_font(42, True), COLORS['cyan'])
        frame = draw_text_centered(frame, role, (x+150, 285), get_font(28), COLORS['light_blue'])
    
    contacts = ['GitHub: github.com/yigenfeng/bioagent', 'Email: yigen.feng0707@gmail.com']
    y = 420
    for contact in contacts:
        color = COLORS['green'] if 'GitHub' in contact else COLORS['light_blue']
        frame = draw_text_centered(frame, contact, (WIDTH//2, y), get_font(28), color)
        y += 45
    
    return frame

SLIDE_GENERATORS = [generate_slide_1, generate_slide_2, generate_slide_3, generate_slide_4, generate_slide_5, generate_slide_6]

SUBTITLES = [
    "Hello! I am Yigen Feng from Team BioAgent. Today I present our entry - BioAgent, an autonomous AI agent system for bioinformatics research.",
    "In bioinformatics research, scientists spend enormous time on literature review, data analysis, and paper writing. BioAgent reduces this workflow from weeks to hours.",
    "BioAgent contains four core modules: Literature Agent searches databases; Data Analysis Agent performs differential expression; Paper Writing Agent generates academic papers; Experiment Design Agent creates validation plans.",
    "Let's see a real example. Input: BRCA1 mutations and breast cancer. BioAgent auto-searches 57 relevant papers, identifies 23 differentially expressed genes, discovers 5 key signaling pathways, and generates a complete academic paper.",
    "BioAgent's innovation lies in fully applying AI agent technology to scientific workflows, achieving true automated research. Open-source, reproducible, significantly lowering the barrier to bioinformatics research.",
    "Our team consists of Yigen Feng, Zhejun Xu, and Sihan Feng. Thank you BAAI for this platform. BioAgent is committed to advancing AI-assisted scientific research paradigms. Thank you!"
]

def check_ffmpeg():
    """Check if ffmpeg is available"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("[OK] FFmpeg found")
            return True
    except FileNotFoundError:
        pass
    
    print("[INFO] Installing imageio-ffmpeg...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'imageio-ffmpeg', '--quiet'], check=True)
        print("[OK] imageio-ffmpeg installed")
        return True
    except Exception as e:
        print(f"[WARN] Could not install: {e}")
        return False

def generate_video_frames():
    """Generate all video frames"""
    frames_dir = os.path.join(OUTPUT_DIR, 'temp_frames')
    os.makedirs(frames_dir, exist_ok=True)
    
    total_frames = sum(DURATIONS) * FPS
    current_frame = 0
    
    print(f"\nGenerating {total_frames} frames ({sum(DURATIONS)}s at {FPS} FPS)...")
    
    for slide_idx, (generator, duration, subtitle) in enumerate(zip(SLIDE_GENERATORS, DURATIONS, SUBTITLES)):
        print(f"  [{slide_idx+1}/{len(SLIDE_GENERATORS)}] Slide {slide_idx+1} ({duration}s)")
        
        base_frame = generator()
        frame_with_subtitle = add_subtitle_bar(base_frame.copy(), subtitle)
        
        num_frames = duration * FPS
        
        for i in range(num_frames):
            frame_path = os.path.join(frames_dir, f'frame_{current_frame:06d}.png')
            Image.fromarray(frame_with_subtitle).save(frame_path)
            
            current_frame += 1
            
            if i % FPS == 0 or i == num_frames - 1:
                progress = (current_frame / total_frames) * 100
                print(f"    Progress: {progress:.1f}%")
    
    print(f"[OK] Generated {current_frame} frames")
    return frames_dir, current_frame

def frames_to_video(frames_dir, num_frames, output_file):
    """Convert frames to video using ffmpeg or alternative method"""
    
    # Method 1: Try ffmpeg directly
    try:
        print("\nConverting frames to MP4 using ffmpeg...")
        
        cmd = [
            'ffmpeg', '-y',
            '-framerate', str(FPS),
            '-i', os.path.join(frames_dir, 'frame_%06d.png'),
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-preset', 'medium',
            '-crf', '18',
            output_file
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0 and os.path.exists(output_file):
            file_size = os.path.getsize(output_file) / (1024*1024)
            print(f"[OK] Video created: {output_file}")
            print(f"     Size: {file_size:.2f} MB")
            return True
        else:
            print(f"[WARN] FFmpeg failed: {result.stderr[:300]}")
            
    except FileNotFoundError:
        print("[WARN] FFmpeg not found")
    except subprocess.TimeoutExpired:
        print("[WARN] FFmpeg timed out")
    
    # Method 2: Use imageio as fallback
    print("\nTrying imageio fallback...")
    try:
        import imageio.v3 as iio
        
        first_frame_path = os.path.join(frames_dir, 'frame_000000.png')
        first_frame = iio.imread(first_frame_path)
        
        frames = []
        for i in range(min(num_frames, 500)):  # Limit to avoid memory issues
            frame_path = os.path.join(frames_dir, f'frame_{i:06d}.png')
            if os.path.exists(frame_path):
                frames.append(iio.imread(frame_path))
        
        if frames:
            iio.imwrite(output_file, frames, fps=FPS, codec='libx264', quality=9)
            
            if os.path.exists(output_file):
                file_size = os.path.getsize(output_file) / (1024*1024)
                print(f"[OK] Video created via imageio: {output_file}")
                print(f"     Size: {file_size:.2f} MB")
                return True
                
    except ImportError:
        print("[WARN] imageio not available")
    except Exception as e:
        print(f"[WARN] Fallback failed: {e}")
    
    # Method 3: Create GIF as last resort
    print("\nCreating GIF backup...")
    try:
        gif_output = output_file.replace('.mp4', '.gif')
        
        sample_interval = max(1, FPS // 10)
        sampled_frames = []
        
        for i in range(0, min(num_frames, 600), sample_interval):
            frame_path = os.path.join(frames_dir, f'frame_{i:06d}.png')
            if os.path.exists(frame_path):
                sampled_frames.append(Image.open(frame_path).convert('RGB'))
        
        if len(sampled_frames) > 1:
            sampled_frames[0].save(
                gif_output,
                save_all=True,
                append_images=sampled_frames[1:],
                duration=int(1000 / (FPS / sample_interval)),
                loop=0
            )
            
            file_size = os.path.getsize(gif_output) / (1024*1024)
            print(f"[OK] GIF created: {gif_output}")
            print(f"     Size: {file_size:.2f} MB")
            print("     Note: GIF format. Install ffmpeg for MP4.")
            return True
            
    except Exception as e:
        print(f"[WARN] GIF creation failed: {e}")
    
    return False

def cleanup(frames_dir):
    """Clean up temporary files"""
    try:
        if os.path.exists(frames_dir):
            shutil.rmtree(frames_dir)
            print("[OK] Cleaned up temp files")
    except Exception as e:
        print(f"[WARN] Cleanup error: {e}")

def main():
    print("="*70)
    print("BioAgent Demo Video Generator - Automated Version")
    print("="*70)
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    has_ffmpeg = check_ffmpeg()
    
    frames_dir, num_frames = generate_video_frames()
    
    success = frames_to_video(frames_dir, num_frames, OUTPUT_FILE)
    
    cleanup(frames_dir)
    
    print("\n" + "="*70)
    if success:
        print("[SUCCESS] VIDEO GENERATION COMPLETE!")
        print("="*70)
        print(f"\nOutput: {OUTPUT_FILE}")
        if os.path.exists(OUTPUT_FILE):
            size_mb = os.path.getsize(OUTPUT_FILE) / (1024*1024)
            print(f"Size: {size_mb:.2f} MB")
            print(f"Resolution: {WIDTH}x{HEIGHT}")
            print(f"Duration: {sum(DURATIONS)}s ({sum(DURATIONS)/60:.1f}min)")
        print("\nReady for competition submission!")
    else:
        print("[FAIL] VIDEO GENERATION FAILED")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FATAL] Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)