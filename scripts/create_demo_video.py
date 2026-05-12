"""
Create Demo Video for BioAgent
This script generates a 3-minute demo video with animations
"""

try:
    from moviepy.editor import *
    from moviepy.video.tools.subtitles import SubtitlesClip
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    import os
    
    print("MoviePy is available, creating demo video...")
    create_video_with_moviepy()
except ImportError:
    print("MoviePy not available. Will create video using alternative method.")
    print("\nPlease install moviepy: pip install moviepy pillow")

def create_video_with_moviepy():
    """Create a professional demo video using MoviePy"""
    
    # Video settings
    width, height = 1920, 1080
    fps = 30
    duration = 180  # 3 minutes
    
    # Create color backgrounds for different sections
    def create_background(text, bg_color=(10, 14, 39), text_color=(0, 255, 255)):
        """Create a background frame with text"""
        img = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(img)
        
        # Try to use a nice font
        try:
            font_title = ImageFont.truetype("arial.ttf", 80)
            font_subtitle = ImageFont.truetype("arial.ttf", 40)
        except:
            font_title = ImageFont.load_default()
            font_subtitle = ImageFont.load_default()
        
        # Draw text
        draw.text((width//2 - 400, height//2 - 100), text, fill=text_color, font=font_title)
        
        return np.array(img)
    
    # Create clips for different sections
    print("Creating intro clip...")
    intro_text = "BioAgent"
    intro_frame = create_background(intro_text)
    intro_clip = ImageClip(intro_frame).set_duration(5)
    
    print("Creating architecture clip...")
    arch_text = "System Architecture"
    arch_frame = create_background(arch_text, bg_color=(26, 31, 77))
    arch_clip = ImageClip(arch_frame).set_duration(10)
    
    print("Creating feature clips...")
    features = [
        "Literature Agent\nPubMed | bioRxiv | arXiv",
        "Data Analysis Agent\nDE | Pathway | Network",
        "Paper Writing Agent\nIMRAD Format",
        "Experiment Design Agent\nValidation Protocols"
    ]
    
    feature_clips = []
    for i, feature in enumerate(features):
        frame = create_background(feature, bg_color=(45, 27, 105))
        clip = ImageClip(frame).set_duration(8)
        feature_clips.append(clip)
    
    print("Creating demo clip...")
    demo_text = "Live Demonstration"
    demo_frame = create_background(demo_text, bg_color=(10, 60, 60))
    demo_clip = ImageClip(demo_frame).set_duration(30)
    
    print("Creating results clip...")
    results_text = "Results & Impact"
    results_frame = create_background(results_text, bg_color=(60, 10, 60))
    results_clip = ImageClip(results_frame).set_duration(15)
    
    print("Creating team clip...")
    team_text = "Team BioAgent\nFeng Yigen | Xu Zhejun | Feng Sihan"
    team_frame = create_background(team_text, bg_color=(10, 14, 39), text_color=(255, 0, 255))
    team_clip = ImageClip(team_frame).set_duration(10)
    
    # Concatenate all clips
    final_clips = [
        intro_clip,
        arch_clip,
    ] + feature_clips + [
        demo_clip,
        results_clip,
        team_clip
    ]
    
    final_video = concatenate_videoclips(final_clips, method="compose")
    
    # Add audio (optional - background music)
    # audio = AudioFileClip("background_music.mp3")
    # final_video = final_video.set_audio(audio)
    
    # Export video
    output_path = "assets/demo.mp4"
    print(f"Exporting video to {output_path}...")
    final_video.write_videofile(
        output_path,
        fps=fps,
        codec='libx264',
        audio=False,
        preset='medium'
    )
    
    print(f"✓ Demo video created: {output_path}")
    return output_path

if __name__ == "__main__":
    create_video_with_moviepy()
