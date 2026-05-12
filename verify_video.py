import json, subprocess, os
import imageio_ffmpeg

ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
video = r'd:\openfang\bioagent\output\BioAgent-Demo.mp4'

print('=== FINAL VIDEO VERIFICATION ===')
print(f'File: {os.path.basename(video)}')
print(f'Size: {os.path.getsize(video)/(1024*1024):.2f} MB')

# Get all streams info
cmd = [ffmpeg_exe.replace('ffmpeg','ffprobe'), '-v', 'quiet', 
      '-show_streams', '-show_format', '-of', 'json', video]
result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)

if result.returncode == 0:
    data = json.loads(result.stdout)
    
    print('\n--- FORMAT INFO ---')
    fmt = data.get('format', {})
    duration = float(fmt.get('duration', 0))
    print(f'Duration: {duration:.1f} seconds ({duration/60:.1f} min)')
    
    print('\n--- STREAMS ---')
    streams = data.get('streams', [])
    for s in streams:
        stype = s.get('codec_type', 'unknown').upper()
        codec = s.get('codec_name', 'unknown')
        
        if stype == 'VIDEO':
            w = s.get('width', '?')
            h = s.get('height', '?')
            print(f'[VIDEO] Codec: {codec}, Resolution: {w}x{h}')
            
        elif stype == 'AUDIO':
            sr = s.get('sample_rate', '?')
            ch = s.get('channels', '?')
            dur = s.get('duration', '?')
            print(f'[AUDIO] Codec: {codec}, SampleRate: {sr}Hz, Channels: {ch}')
    
    has_audio = any(s.get('codec_type') == 'audio' for s in streams)
    has_video = any(s.get('codec_type') == 'video' for s in streams)
    
    print('\n' + '='*50)
    if has_audio and has_video:
        print('[SUCCESS] VIDEO HAS BOTH VIDEO + AUDIO!')
        print('='*50)
    elif has_video:
        print('[PROBLEM] Video only, NO AUDIO!')
    else:
        print('[ERROR] Invalid video!')
else:
    print(f'Error: {result.stderr[:300]}')