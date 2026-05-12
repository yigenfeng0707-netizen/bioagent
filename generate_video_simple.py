#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
BioAgent Demo Video Generator - Simplified Version
使用imageio直接生成MP4视频
"""

import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio

# 配置参数
WIDTH = 1920
HEIGHT = 1080
FPS = 24
DURATION_PER_SLIDE = [20, 30, 30, 30, 30, 20]
OUTPUT_DIR = r"d:\openfang\bioagent\output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "BioAgent-Demo.mp4")

# 颜色定义 (RGB)
COLORS = {
    'bg1': np.array([10, 14, 39]),
    'bg2': np.array([26, 31, 77]),
    'bg3': np.array([45, 27, 105]),
    'cyan': np.array([0, 255, 255]),
    'green': np.array([0, 255, 136]),
    'purple': np.array([255, 0, 255]),
    'white': np.array([255, 255, 255]),
    'light_blue': np.array([176, 196, 222]),
}

def get_font(size):
    """获取字体"""
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    
    return ImageFont.load_default()

def create_gradient_frame(color1, color2):
    """创建渐变背景帧"""
    frame = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = color1 + (color2 - color1) * ratio
        frame[y, :] = color.astype(np.uint8)
    
    return frame

def draw_text_on_frame(frame, text, position, font, color, anchor='lt'):
    """在帧上绘制文字"""
    img = Image.fromarray(frame)
    draw = ImageDraw.Draw(img)
    
    if anchor == 'mm':
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = position[0] - text_width // 2
        y = position[1] - text_height // 2
    elif anchor == 'mt':
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        x = position[0] - text_width // 2
        y = position[1]
    else:
        x, y = position
    
    draw.text((x, y), text, font=font, fill=tuple(color))
    
    return np.array(img)

def add_subtitle_bar(frame, subtitle_text):
    """添加底部字幕栏"""
    # 创建字幕条（半透明黑色）
    bar_height = 120
    
    # 创建渐变遮罩
    for y in range(bar_height):
        alpha = int(230 * (1 - y / bar_height * 0.3))  # 从230到161的渐变透明度
        frame[HEIGHT - bar_height + y, :] = [
            max(0, min(255, int(frame[HEIGHT - bar_height + y, :, c][0] * (1 - alpha/255))))
            if c < 3 else 0
            for c in range(3)
        ]
    
    # 简化：直接覆盖半透明层
    overlay = frame.copy()
    overlay[HEIGHT-bar_height:, :] = [0, 0, 0]
    
    # 混合
    alpha = 0.9
    frame[HEIGHT-bar_height:, :] = (
        frame[HEIGHT-bar_height:, :] * (1-alpha) + 
        overlay[HEIGHT-bar_height:, :] * alpha
    ).astype(np.uint8)
    
    # 绘制字幕文字
    frame = draw_text_on_frame(
        frame, 
        subtitle_text,
        (WIDTH//2, HEIGHT - bar_height + 40),
        get_font(28),
        COLORS['white'],
        anchor='mt'
    )
    
    return frame

def generate_slide_1():
    """标题页"""
    frame = create_gradient_frame(COLORS['bg1'], COLORS['bg2'])
    
    # 标题
    frame = draw_text_on_frame(
        frame, 
        "🧬 BioAgent",
        (WIDTH//2, HEIGHT//3),
        get_font(90),
        COLORS['cyan'],
        anchor='mt'
    )
    
    # 副标题
    frame = draw_text_on_frame(
        frame,
        "自主AI生物信息学研究智能体",
        (WIDTH//2, HEIGHT//3 + 150),
        get_font(42),
        COLORS['light_blue'],
        anchor='mt'
    )
    
    # 信息
    frame = draw_text_on_frame(
        frame,
        "北京智源大会 Agent for Science 2026 参赛作品",
        (WIDTH//2, HEIGHT//3 + 250),
        get_font(34),
        COLORS['green'],
        anchor='mt'
    )
    
    return frame

def generate_slide_2():
    """研究挑战页"""
    frame = create_gradient_frame(COLORS['bg2'], COLORS['bg3'])
    
    # 标题
    frame = draw_text_on_frame(
        frame,
        "🎯 研究挑战",
        (100, 80),
        get_font(60),
        COLORS['cyan']
    )
    
    bullets = [
        ("生物医学研究产生海量数据，分析复杂", None),
        ("文献综述需要数周甚至数月时间", None),
        ("数据分析需要专业编程技能", None),
        ("论文撰写耗时且易出错", None),
        ("计算生物学面临可重复性危机", None),
    ]
    
    y = 200
    for bullet, highlight in bullets:
        frame = draw_text_on_frame(
            frame,
            f"▸ {bullet}",
            (120, y),
            get_font(38),
            COLORS['light_blue']
        )
        y += 70
    
    return frame

def generate_slide_3():
    """解决方案页"""
    frame = create_gradient_frame(COLORS['bg3'], COLORS['bg1'])
    
    # 标题
    frame = draw_text_on_frame(
        frame,
        "💡 解决方案",
        (100, 60),
        get_font(60),
        COLORS['cyan']
    )
    
    cards = [
        ("📚 文献检索Agent", "自动搜索PubMed、bioRxiv、arXiv"),
        ("📊 数据分析Agent", "差异表达、通路富集、网络分析"),
        ("📝 论文撰写Agent", "生成IMRAD格式学术论文"),
        ("🔬 实验设计Agent", "创建验证实验方案"),
    ]
    
    card_width = 700
    card_height = 280
    margin = 50
    start_x = (WIDTH - 2*card_width - margin) // 2
    start_y = 180
    
    for i, (title, desc) in enumerate(cards):
        row = i // 2
        col = i % 2
        x = start_x + col*(card_width+margin)
        y = start_y + row*(card_height+margin)
        
        # 绘制卡片背景（简化为矩形）
        frame[y:y+card_height, x:x+card_width] = [0, 80, 120]
        
        # 卡片标题
        frame = draw_text_on_frame(frame, title, (x+25, y+25), get_font(36), COLORS['cyan'])
        
        # 卡片内容
        frame = draw_text_on_frame(frame, desc, (x+25, y+85), get_font(28), COLORS['light_blue'])
    
    return frame

def generate_slide_4():
    """运行演示页"""
    frame = create_gradient_frame(COLORS['bg1'], COLORS['bg2'])
    
    # 标题
    frame = draw_text_on_frame(
        frame,
        "🚀 运行演示",
        (100, 80),
        get_font(60),
        COLORS['cyan']
    )
    
    code_lines = [
        ('$ python main.py demo --topic "BRCA1 mutations"', 'prompt'),
        ('✓ 文献检索完成: 57篇论文分析', 'success'),
        ('✓ 数据分析完成: 23个显著基因', 'success'),
        ('✓ 论文生成: 3200字完整论文', 'success'),
        ('✓ 实验设计: 完整验证方案', 'success'),
    ]
    
    # 代码框背景
    code_box_y = 200
    code_box_h = 500
    frame[code_box_y:code_box_h+code_box_y, 200:1720] = [26, 26, 46]
    
    y = code_box_y + 40
    for line, line_type in code_lines:
        color = COLORS['green'] if line_type == 'prompt' else COLORS['cyan']
        frame = draw_text_on_frame(frame, line, (235, y), get_font(30), color)
        y += 60
    
    return frame

def generate_slide_5():
    """结果与创新页"""
    frame = create_gradient_frame(COLORS['bg2'], COLORS['bg3'])
    
    # 标题
    frame = draw_text_on_frame(
        frame,
        "📈 结果与创新",
        (100, 60),
        get_font(60),
        COLORS['cyan']
    )
    
    metrics = [('127+', '文献分析/主题'), ('23', '显著基因'), ('5', '关键通路'), ('4', 'AI智能体')]
    
    # 指标
    start_x = (WIDTH - 4*250 - 3*60) // 2
    for i, (num, label) in enumerate(metrics):
        x = start_x + i*(250+60)
        frame = draw_text_on_frame(frame, num, (x+125, 170), get_font(90), COLORS['purple'], anchor='mt')
        frame = draw_text_on_frame(frame, label, (x+125, 280), get_font(28), COLORS['light_blue'], anchor='mt')
    
    bullets = ['研究周期: 数周 → 数小时', '100%可重复分析流程', '开源且免费使用']
    y = 450
    for bullet in bullets:
        frame = draw_text_on_frame(frame, f"▸ {bullet}", (200, y), get_font(36), COLORS['light_blue'])
        y += 65
    
    return frame

def generate_slide_6():
    """团队页"""
    frame = create_gradient_frame(COLORS['bg3'], COLORS['bg1'])
    
    # 标题
    frame = draw_text_on_frame(
        frame,
        "👥 Team BioAgent",
        (100, 80),
        get_font(60),
        COLORS['cyan']
    )
    
    team = [('冯亦根', '项目负责人与架构设计'), ('徐浙君', '算法开发'), ('冯思涵', '数据分析与验证')]
    
    start_x = (WIDTH - 3*300 - 2*80) // 2
    for i, (name, role) in enumerate(team):
        x = start_x + i*(300+80)
        frame = draw_text_on_frame(frame, name, (x+150, 220), get_font(42), COLORS['cyan'], anchor='mt')
        frame = draw_text_on_frame(frame, role, (x+150, 285), get_font(28), COLORS['light_blue'], anchor='mt')
    
    contacts = ['GitHub: github.com/yigenfeng/bioagent', 'Email: yigen.feng0707@gmail.com']
    y = 420
    for contact in contacts:
        color = COLORS['green'] if 'GitHub' in contact else COLORS['light_blue']
        frame = draw_text_on_frame(frame, contact, (WIDTH//2, y), get_font(28), color, anchor='mt')
        y += 45
    
    return frame

SUBTITLES = [
    "大家好！我是来自Team BioAgent的冯亦根。今天我向大家展示我们的参赛作品——BioAgent，一个用于生物信息学研究的自主AI智能体系统。",
    "在生物信息学研究中，研究人员需要花费大量时间进行文献检索、数据分析和论文撰写。我们的BioAgent系统通过AI技术，将整个研究流程从数周缩短到数小时。",
    "BioAgent包含四个核心模块：文献检索Agent自动搜索数据库；数据分析Agent执行差异表达分析；论文撰写Agent自动生成学术论文；实验设计Agent创建验证方案。",
    "让我们看一个实际案例。输入研究主题BRCA1突变与乳腺癌，BioAgent自动检索57篇相关文献，识别23个显著差异表达基因，发现5条关键信号通路。",
    "BioAgent的创新在于将AI智能体技术完整应用于科研流程，实现了真正的自动化研究。系统开源、可复现，显著降低了生物信息学研究的门槛。",
    "我们的团队由冯亦根、徐浙君和冯思涵组成。感谢智源大会提供这个平台，BioAgent致力于推动AI辅助科学研究的新范式。谢谢！"
]

SLIDE_GENERATORS = [
    generate_slide_1,
    generate_slide_2,
    generate_slide_3,
    generate_slide_4,
    generate_slide_5,
    generate_slide_6,
]

def main():
    print("=" * 60)
    print("BioAgent Demo Video Generator")
    print("=" * 60)
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    writer = imageio.get_writer(OUTPUT_FILE, fps=FPS, macro_block_size=None)
    
    total_frames = sum(DURATION_PER_SLIDE) * FPS
    current_frame = 0
    
    print(f"\n正在生成视频...")
    print(f"分辨率: {WIDTH}x{HEIGHT}")
    print(f"帧率: {FPS} FPS")
    print(f"总时长: {sum(DURATION_PER_SLIDE)} 秒 ({sum(DURATION_PER_SLIDE)/60:.1f} 分钟)")
    print(f"总帧数: {total_frames}")
    
    for slide_idx, (generator, duration, subtitle) in enumerate(zip(SLIDE_GENERATORS, DURATION_PER_SLIDE, SUBTITLES)):
        print(f"\n[{slide_idx+1}/{len(SLIDE_GENERATORS)}] 正在生成幻灯片 {slide_idx+1}...")
        
        # 生成静态帧
        base_frame = generator()
        
        # 添加字幕
        frame_with_subtitle = add_subtitle_bar(base_frame.copy(), subtitle)
        
        # 为该幻灯片生成所有帧
        num_frames = duration * FPS
        
        for i in range(num_frames):
            writer.append_data(frame_with_subtitle)
            
            # 进度显示
            current_frame += 1
            if current_frame % (FPS * 10) == 0 or i == num_frames - 1:
                progress = (current_frame / total_frames) * 100
                print(f"  进度: {progress:.1f}% ({current_frame}/{total_frames}) 帧")
    
    writer.close()
    
    print("\n" + "=" * 60)
    print("✅ 视频生成完成!")
    print("=" * 60)
    print(f"\n输出文件: {OUTPUT_FILE}")
    print(f"文件大小: {os.path.getsize(OUTPUT_FILE)/1024/1024:.2f} MB")
    print("\n视频已准备就绪，可以直接提交到比赛！")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)