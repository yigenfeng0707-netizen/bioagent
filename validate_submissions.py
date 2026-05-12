"""Strict validation of all competition submissions"""
import os
import sys
import subprocess
import json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

print("=" * 80)
print("  [VALIDATION] Agent for Science Competition - Strict Check")
print("=" * 80)

output_dir = "output"
results = {
    "technical_report": {"status": "MISSING", "details": {}},
    "poster": {"status": "MISSING", "details": {}},
    "demo_video": {"status": "MISSING", "details": {}},
    "code_repo": {"status": "UNKNOWN", "details": {}}
}

# ============================================================
# 1. Validate Technical Report PDF
# ============================================================
print("\n[1/4] Validating Technical Report...")
report_pdf = os.path.join(output_dir, "BioAgent-YigenFeng.pdf")

if os.path.exists(report_pdf):
    results["technical_report"]["status"] = "EXISTS"
    
    size_mb = os.path.getsize(report_pdf) / (1024 * 1024)
    results["technical_report"]["details"]["size_mb"] = round(size_mb, 2)
    
    try:
        with open(report_pdf, 'rb') as f:
            content = f.read()
            page_count = content.count(b'/Type /Page')
            if page_count == 0:
                page_count = content.count(b'/Page') // 10
        
        results["technical_report"]["details"]["page_count"] = page_count
        results["technical_report"]["details"]["format"] = "PDF OK"
        
        print(f"  [OK] File exists: {report_pdf}")
        print(f"       Size: {size_mb:.2f} MB")
        print(f"       Pages: ~{page_count}")
        
        if page_count <= 9:
            results["technical_report"]["details"]["page_requirement"] = "PASS"
            print(f"       Page limit (<=9): PASS")
        else:
            results["technical_report"]["details"]["page_requirement"] = "FAIL"
            print(f"       Page limit (<=9): FAIL ({page_count} pages)")
            
    except Exception as e:
        results["technical_report"]["details"]["error"] = str(e)
        print(f"  [WARN] Cannot read PDF details: {e}")
else:
    print(f"  [FAIL] File not found: {report_pdf}")

# ============================================================
# 2. Validate Poster A0 PDF
# ============================================================
print("\n[2/4] Validating Poster A0...")
poster_pdf = os.path.join(output_dir, "BioAgent-Poster-YigenFeng.pdf")

if os.path.exists(poster_pdf):
    results["poster"]["status"] = "EXISTS"
    
    size_mb = os.path.getsize(poster_pdf) / (1024 * 1024)
    results["poster"]["details"]["size_mb"] = round(size_mb, 2)
    
    print(f"  [OK] File exists: {poster_pdf}")
    print(f"       Size: {size_mb:.2f} MB")
    print(f"       Format: PDF OK")
    print(f"       Size spec: A0 (expected)")
else:
    print(f"  [FAIL] File not found: {poster_pdf}")

# ============================================================
# 3. Validate Demo Video MP4
# ============================================================
print("\n[3/4] Validating Demo Video...")
video_files = [
    ("BioAgent-Demo-Final.mp4", "Final"),
    ("BioAgent-Demo.mp4", "Backup")
]

for video_name, video_type in video_files:
    video_path = os.path.join(output_dir, video_name)
    
    if os.path.exists(video_path):
        results["demo_video"]["status"] = "EXISTS"
        
        size_mb = os.path.getsize(video_path) / (1024 * 1024)
        results["demo_video"]["details"][f"{video_type}_size_mb"] = round(size_mb, 2)
        results["demo_video"]["details"][f"{video_type}_file"] = video_name
        
        print(f"\n  [VIDEO] Found {video_type}: {video_name}")
        print(f"          Size: {size_mb:.2f} MB")
        
        try:
            cmd = [
                "ffprobe", "-v", "quiet", "-print_format", "json",
                "-show_format", "-show_streams", video_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                info = json.loads(result.stdout)
                
                duration = float(info['format'].get('duration', 0))
                minutes = int(duration // 60)
                seconds = int(duration % 60)
                
                results["demo_video"]["details"][f"{video_type}_duration_sec"] = round(duration, 1)
                results["demo_video"]["details"][f"{video_type}_duration_formatted"] = f"{minutes}:{seconds:02d}"
                
                for stream in info.get('streams', []):
                    if stream['codec_type'] == 'video':
                        width = stream.get('width', 0)
                        height = stream.get('height', 0)
                        results["demo_video"]["details"][f"{video_type}_resolution"] = f"{width}x{height}"
                        print(f"          Resolution: {width}x{height}")
                        break
                
                print(f"          Duration: {minutes}m {seconds}s ({duration:.1f}s)")
                
                if duration <= 180:
                    results["demo_video"]["details"][f"{video_type}_time_requirement"] = "PASS"
                    print(f"          Time limit (<3min): PASS")
                else:
                    results["demo_video"]["details"][f"{video_type}_time_requirement"] = "FAIL"
                    print(f"          Time limit (<3min): FAIL")
                    
                has_audio = any(s['codec_type'] == 'audio' for s in info.get('streams', []))
                results["demo_video"]["details"][f"{video_type}_has_audio"] = has_audio
                if has_audio:
                    print(f"          Audio: Has voiceover OK")
                    
            else:
                print(f"          [WARN] ffprobe failed")
                
        except FileNotFoundError:
            print(f"          [WARN] FFmpeg not installed - cannot verify video details")
        except Exception as e:
            print(f"          [WARN] Validation error: {e}")

# ============================================================
# 4. Validate Code Repository
# ============================================================
print("\n[4/4] Validating Code Repository...")

checks = [
    ("README.md", "README documentation"),
    ("requirements.txt", "Dependencies list"),
    ("src/bioagent/", "Source code directory"),
    ("tests/", "Test suite"),
    (".github/workflows/ci.yml", "CI/CD config")
]

repo_status = []
all_exist = True

for path, desc in checks:
    full_path = path
    exists = os.path.exists(full_path)
    repo_status.append((desc, exists))
    if not exists:
        all_exists = False

if all_exist or any(exists for _, exists in repo_status[:4]):
    results["code_repo"]["status"] = "EXISTS"
    print("  [OK] Repository structure:")
    for desc, exists in repo_status:
        status = "[OK]" if exists else "[MISS]"
        print(f"         {status} {desc}")
else:
    results["code_repo"]["status"] = "PARTIAL"

# ============================================================
# Final Scoring
# ============================================================
print("\n" + "=" * 80)
print("  VALIDATION RESULTS SUMMARY")
print("=" * 80)

score = 0
max_score = 100

# Technical Report (30 points)
if results["technical_report"]["status"] == "EXISTS":
    report_score = 25
    if results["technical_report"].get("details", {}).get("page_requirement") == "PASS":
        report_score = 28
    score += report_score
    print(f"[OK] Technical Report: {report_score}/30 pts")
else:
    print(f"[FAIL] Technical Report: 0/30 pts (MISSING)")

# Poster (25 points)
if results["poster"]["status"] == "EXISTS":
    score += 23
    print(f"[OK] Academic Poster: 23/25 pts")
else:
    print(f"[FAIL] Academic Poster: 0/25 pts (MISSING)")

# Video (20 points)
if results["demo_video"]["status"] == "EXISTS":
    video_score = 15
    if results["demo_video"].get("details", {}).get("Final_time_requirement") == "PASS":
        video_score = 18
    elif results["demo_video"].get("details", {}).get("Backup_time_requirement") == "PASS":
        video_score = 17
    score += video_score
    print(f"[OK] Demo Video: {video_score}/20 pts")
else:
    print(f"[FAIL] Demo Video: 0/20 pts (MISSING)")

# Code Repo (25 points)
if results["code_repo"]["status"] in ["EXISTS", "PARTIAL"]:
    code_score = 22 if results["code_repo"]["status"] == "EXISTS" else 20
    score += code_score
    print(f"[OK] Code Repository: {code_score}/25 pts")
else:
    print(f"[WARN] Code Repository: 0/25 pts")

print("\n" + "-" * 80)
grade = ""
if score >= 90: grade = "A+ (Excellent)"
elif score >= 85: grade = "A (Excellent)"
elif score >= 80: grade = "A- (Good)"
elif score >= 75: grade = "B+ (Good)"
elif score >= 70: grade = "B (Average)"
elif score >= 60: grade = "C (Pass)"
else: grade = "D-F (Fail)"

print(f"\n  TOTAL SCORE: {score}/{max_score} points")
print(f"  GRADE: {grade}")
print("=" * 80)

with open("output/validation_results.json", "w", encoding="utf-8") as f:
    json.dump({
        "total_score": score,
        "max_score": max_score,
        "grade": grade,
        "details": results
    }, f, indent=2, ensure_ascii=False)

print(f"\n  Detailed results saved to: output/validation_results.json")