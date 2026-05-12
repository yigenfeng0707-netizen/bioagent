"""
完整视频合成脚本 - 生成带语音讲解的MP4视频
"""

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os
from pathlib import Path
import asyncio
import edge_tts

# 定义幻灯片内容
slides = [
    {
        "title": "🧬 BioAgent",
        "subtitle": "自主AI生物信息学研究智能体",
        "extra": "北京智源大会 Agent for Science 2026 参赛作品",
        "text": "大家好！我是来自Team BioAgent的冯亦根。今天我向大家展示我们的参赛作品——BioAgent，一个用于生物信息学研究的自主AI智能体系统。",
        "bg_color": (10, 14, 39)
    },
    {
        "title": "🎯 研究挑战",
        "items": [
            "生物医学研究产生海量数据，分析复杂",
            "文献综述需要数周甚至数月时间",
            "数据分析需要专业编程技能",
            "论文撰写耗时且易出错",
            "计算生物学面临可重复性危机"
        ],
        "text": "在生物信息学研究中，研究人员需要花费大量时间进行文献检索、数据分析和论文撰写。我们的BioAgent系统通过AI技术，将整个研究流程从数周缩短到数小时。",
        "bg_color": (26, 31, 77)
    },
    {
        "title": "💡 解决方案",
        "items": [
            "📚 文献检索Agent - 自动搜索PubMed、bioRxiv、arXiv",
            "📊 数据分析Agent - 差异表达、通路富集、网络分析",
            "📝 论文撰写Agent - 生成IMRAD格式学术论文",
            "🔬 实验设计Agent - 创建验证实验方案"
        ],
        "text": "BioAgent包含四个核心模块：文献检索Agent自动搜索PubMed、bioRxiv和arXiv数据库；数据分析Agent执行差异表达分析、通路富集和网络分析；论文撰写Agent自动生成学术论文；实验设计Agent创建验证方案。",
        "bg_color": (45, 27, 105)
    },
    {
        "title": "🚀 运行演示",
        "items": [
            "输入主题: BRCA1 mutations in breast cancer",
            "✓ 文献检索: 57篇论文分析",
            "✓ 数据分析: 23个显著基因",
            "✓ 论文生成: 3200字完整论文",
            "✓ 实验设计: 完整验证方案"
        ],
        "text": "让我们看一个实际案例。输入研究主题BRCA1突变与乳腺癌，BioAgent自动检索57篇相关文献，识别23个显著差异表达基因，发现5条关键信号通路，并生成完整的学术论文。",
        "bg_color": (10, 14, 39)
    },
    {
        "title": "📈 结果与创新",
        "items": [
            "127+ 文献分析/主题",
            "23 显著基因识别",
            "5 关键通路发现",
            "4 AI智能体协同工作",
            "研究周期: 数周 → 数小时",
            "100%可重复，开源且免费使用"
        ],
        "text": "BioAgent的创新在于将AI智能体技术完整应用于科研流程，实现了真正的自动化研究。系统开源、可复现，显著降低了生物信息学研究的门槛。",
        "bg_color": (26, 31, 77)
    },
    {
        "title": "👥 Team BioAgent",
        "items": [
            "冯亦根 - 项目负责人与架构设计",
            "徐浙君 - 算法开发",
            "冯思涵 - 数据分析与验证",
            "",
            "GitHub: github.com/yigenfeng/bioagent",
            "Email: yigen.feng0707@gmail.com",
            "",
            "感谢智源大会！谢谢！"
        ],
        "text": "我们的团队由冯亦根、徐浙君和冯思涵组成。感谢智源大会提供这个平台，BioAgent致力于推动AI辅助科学研究的新范式。谢谢！",
        "bg_color": (45, 27, 105)
    }
]

WIDTH, HEIGHT = 1920, 1080

def get_font(size):
    """获取中文字体"""
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
        "C:/Windows/Fonts/simhei.ttf",  # 黑体
        "C:/Windows/Fonts/simsun.ttc",  # 宋体
        "C:/Windows/Fonts/arial.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    return ImageFont.load_default()

def create_slide_frame(slide_data, slide_num):
    """创建单帧幻灯片"""
    img = Image.new('RGB', (WIDTH, HEIGHT), slide_data["bg_color"])
    draw = ImageDraw.Draw(img)
    
    # 标题
    title_font = get_font(80)
    title_color = (0, 255, 255)
    title = slide_data["title"]
    
    # 计算标题位置
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (WIDTH - title_width) // 2
    draw.text((title_x, 80), title, fill=title_color, font=title_font)
    
    # 内容项
    if "subtitle" in slide_data:
        subtitle_font = get_font(55)
        subtitle_color = (176, 196, 222)
        subtitle = slide_data["subtitle"]
        sub_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
        sub_width = sub_bbox[2] - sub_bbox[0]
        draw.text(((WIDTH - sub_width) // 2, 200), subtitle, fill=subtitle_color, font=subtitle_font)
        
        extra_font = get_font(40)
        extra_color = (0, 255, 204)
        extra = slide_data.get("extra", "")
        ex_bbox = draw.textbbox((0, 0), extra, font=extra_font)
        draw.text(((WIDTH - (ex_bbox[2] - ex_bbox[0])) // 2, 300), extra, fill=extra_color, font=extra_font)
    
    if "items" in slide_data:
        item_font = get_font(42)
        item_color = (208, 224, 240)
        y_pos = 280
        for item in slide_data["items"]:
            item_bbox = draw.textbbox((0, 0), item, font=item_font)
            item_width = item_bbox[2] - item_bbox[0]
            draw.text(((WIDTH - item_width) // 2, y_pos), item, fill=item_color, font=item_font)
            y_pos += 75
    
    # 底部语音字幕
    subtitle_bg_color = (0, 0, 0, 180)
    subtitle_text = slide_data["text"]
    subtitle_font = get_font(36)
    subtitle_color = (255, 255, 255)
    
    # 计算字幕位置
    sub_bbox = draw.textbbox((0, 0), subtitle_text, font=subtitle_font)
    sub_width = sub_bbox[2] - sub_bbox[0]
    
    # 绘制字幕背景
    bg_margin = 30
    bg_x1 = (WIDTH - sub_width) // 2 - bg_margin
    bg_y1 = HEIGHT - 150
    bg_x2 = (WIDTH + sub_width) // 2 + bg_margin
    bg_y2 = HEIGHT - 60
    
    # 绘制半透明背景
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.rounded_rectangle([bg_x1, bg_y1, bg_x2, bg_y2], radius=15, fill=(0, 0, 0, 180))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    draw = ImageDraw.Draw(img)
    
    # 绘制字幕文本
    draw.text(((WIDTH - sub_width) // 2, HEIGHT - 140), subtitle_text, fill=subtitle_color, font=subtitle_font)
    
    # 页码
    page_font = get_font(30)
    page_text = f"{slide_num} / {len(slides)}"
    page_bbox = draw.textbbox((0, 0), page_text, font=page_font)
    draw.text((WIDTH - 100 - (page_bbox[2] - page_bbox[0]), HEIGHT - 40), page_text, fill=(128, 128, 128), font=page_font)
    
    return np.array(img)

async def generate_all_voiceovers():
    """生成所有语音文件"""
    audio_dir = Path("assets/audio")
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    print("🎤 正在生成语音文件...")
    
    voice_files = []
    
    for i, slide in enumerate(slides, 1):
        output_file = audio_dir / f"slide_{i}.mp3"
        voice_files.append(output_file)
        
        if output_file.exists() and output_file.stat().st_size > 0:
            print(f"  ✓ 第{i}页语音已存在")
            continue
        
        print(f"  生成第{i}页语音 ({len(slide['text'])}字)...")
        
        try:
            communicate = edge_tts.Communicate(slide["text"], "zh-CN-YunxiNeural", rate="+5%")
            await communicate.save(str(output_file))
            print(f"  ✓ 第{i}页语音生成完成")
        except Exception as e:
            print(f"  ✗ 第{i}页语音生成失败: {e}")
            # 尝试备用声音
            try:
                communicate = edge_tts.Communicate(slide["text"], "zh-CN-XiaoxiaoNeural", rate="+5%")
                await communicate.save(str(output_file))
                print(f"  ✓ 第{i}页语音生成完成 (备用声音)")
            except Exception as e2:
                print(f"  ✗ 备用声音也失败: {e2}")
    
    print("\n✅ 所有语音文件生成完成！")
    return voice_files

def get_audio_duration(audio_file):
    """获取音频文件时长（秒）"""
    try:
        from mutagen.mp3 import MP3
        audio = MP3(str(audio_file))
        return audio.info.length
    except:
        # 估算：中文约4字/秒
        return 15  # 默认15秒

if __name__ == "__main__":
    print("=" * 60)
    print("BioAgent Demo视频生成器 v2.0")
    print("=" * 60)
    print()
    
    # 步骤1: 生成语音
    print("步骤1: 生成语音文件")
    print("-" * 60)
    voice_files = asyncio.run(generate_all_voiceovers())
    print()
    
    # 步骤2: 安装依赖
    print("步骤2: 检查依赖...")
    print("-" * 60)
    try:
        from moviepy.editor import *
        print("✓ moviepy已安装")
    except ImportError:
        print("✗ 需要安装moviepy和mutagen")
        print("运行: pip install moviepy mutagen pillow edge-tts")
        print()
        print("请运行以下命令后重新执行此脚本:")
        print("  pip install moviepy mutagen pillow edge-tts")
        exit(1)
    
    print()
    print("步骤3: 合成视频")
    print("-" * 60)
    print("⚠️ 视频合成需要一些时间，请耐心等待...")
    print()
    
    # 创建所有幻灯片剪辑
    clips = []
    
    for i, (slide, voice_file) in enumerate(zip(slides, voice_files), 1):
        print(f"  创建第{i}页视频...")
        
        # 获取音频时长
        duration = get_audio_duration(voice_file) if voice_file.exists() else 15
        print(f"    音频时长: {duration:.1f}秒")
        
        # 创建帧
        frame = create_slide_frame(slide, i)
        clip = ImageClip(frame).set_duration(duration)
        
        # 添加音频
        if voice_file.exists():
            try:
                audio = AudioFileClip(str(voice_file))
                clip = clip.set_audio(audio)
                print(f"    ✓ 第{i}页完成")
            except Exception as e:
                print(f"    ✗ 音频添加失败: {e}")
        else:
            print(f"    ⚠ 无音频文件")
        
        clips.append(clip)
    
    # 合并所有剪辑
    print("\n  合并所有视频片段...")
    final_video = concatenate_videoclips(clips, method="compose")
    
    # 输出视频
    output_path = "assets/demo.mp4"
    print(f"\n  导出视频: {output_path}")
    print("  这可能需要几分钟时间...")
    
    final_video.write_videofile(
        output_path,
        fps=24,
        codec='libx264',
        audio_codec='aac',
        preset='medium',
        threads=4
    )
    
    print(f"\n✅ 视频生成完成！")
    print(f"📹 文件位置: {os.path.abspath(output_path)}")
    print()
