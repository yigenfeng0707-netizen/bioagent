#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
BioAgent Demo Video Generator
自动生成比赛所需的MP4演示视频
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (
    ImageClip, TextClip, CompositeVideoClip, 
    concatenate_videoclips, ColorClip, AudioFileClip
)
import numpy as np

# 配置参数
WIDTH = 1920
HEIGHT = 1080
FPS = 30
DURATION_PER_SLIDE = [20, 30, 30, 30, 30, 20]  # 每张幻灯片时长（秒）
OUTPUT_DIR = r"d:\openfang\bioagent\output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "BioAgent-Demo.mp4")

# 颜色定义
COLORS = {
    'bg1': (10, 14, 39),      # 深蓝黑
    'bg2': (26, 31, 77),      # 中蓝紫
    'bg3': (45, 27, 105),     # 紫色
    'cyan': (0, 255, 255),
    'green': (0, 255, 136),
    'purple': (255, 0, 255),
    'white': (255, 255, 255),
    'light_blue': (176, 196, 222),
    'dark_bg': (26, 26, 46),
}

# 幻灯片内容
SLIDES_CONTENT = [
    {
        'title': '🧬 BioAgent',
        'subtitle': '自主AI生物信息学研究智能体',
        'info': '北京智源大会 Agent for Science 2026 参赛作品',
        'type': 'title',
        'gradient': (COLORS['bg1'], COLORS['bg2'])
    },
    {
        'title': '🎯 研究挑战',
        'bullets': [
            '生物医学研究产生海量数据，分析复杂',
            '文献综述需要数周甚至数月时间',
            '数据分析需要专业编程技能',
            '论文撰写耗时且易出错',
            '计算生物学面临可重复性危机'
        ],
        'type': 'bullets',
        'gradient': (COLORS['bg2'], COLORS['bg3'])
    },
    {
        'title': '💡 解决方案',
        'cards': [
            ('📚 文献检索Agent', '自动搜索PubMed、bioRxiv、arXiv'),
            ('📊 数据分析Agent', '差异表达、通路富集、网络分析'),
            ('📝 论文撰写Agent', '生成IMRAD格式学术论文'),
            ('🔬 实验设计Agent', '创建验证实验方案')
        ],
        'type': 'cards',
        'gradient': (COLORS['bg3'], COLORS['bg1'])
    },
    {
        'title': '🚀 运行演示',
        'code': [
            ('$ python main.py demo --topic "BRCA1 mutations"', 'prompt'),
            ('✓ 文献检索完成: 57篇论文分析', 'success'),
            ('✓ 数据分析完成: 23个显著基因', 'success'),
            ('✓ 论文生成: 3200字完整论文', 'success'),
            ('✓ 实验设计: 完整验证方案', 'success')
        ],
        'type': 'code',
        'gradient': (COLORS['bg1'], COLORS['bg2'])
    },
    {
        'title': '📈 结果与创新',
        'metrics': [('127+', '文献分析/主题'), ('23', '显著基因'), 
                   ('5', '关键通路'), ('4', 'AI智能体')],
        'bullets': ['研究周期: 数周 → 数小时', '100%可重复分析流程', '开源且免费使用'],
        'type': 'metrics',
        'gradient': (COLORS['bg2'], COLORS['bg3'])
    },
    {
        'title': '👥 Team BioAgent',
        'team': [('冯亦根', '项目负责人与架构设计'), 
                ('徐浙君', '算法开发'), 
                ('冯思涵', '数据分析与验证')],
        'contact': ['GitHub: github.com/yigenfeng/bioagent', 'Email: yigen.feng0707@gmail.com'],
        'type': 'team',
        'gradient': (COLORS['bg3'], COLORS['bg1'])
    }
]

SUBTITLES = [
    "大家好！我是来自Team BioAgent的冯亦根。今天我向大家展示我们的参赛作品——BioAgent，一个用于生物信息学研究的自主AI智能体系统。",
    "在生物信息学研究中，研究人员需要花费大量时间进行文献检索、数据分析和论文撰写。我们的BioAgent系统通过AI技术，将整个研究流程从数周缩短到数小时。",
    "BioAgent包含四个核心模块：文献检索Agent自动搜索PubMed、bioRxiv和arXiv数据库；数据分析Agent执行差异表达分析、通路富集和网络分析；论文撰写Agent自动生成学术论文；实验设计Agent创建验证方案。",
    "让我们看一个实际案例。输入研究主题BRCA1突变与乳腺癌，BioAgent自动检索57篇相关文献，识别23个显著差异表达基因，发现5条关键信号通路，并生成完整的学术论文。",
    "BioAgent的创新在于将AI智能体技术完整应用于科研流程，实现了真正的自动化研究。系统开源、可复现，显著降低了生物信息学研究的门槛。",
    "我们的团队由冯亦根、徐浙君和冯思涵组成。感谢智源大会提供这个平台，BioAgent致力于推动AI辅助科学研究的新范式。谢谢！"
]


def get_font(size, bold=False):
    """获取字体"""
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",      # 微软雅黑
        "C:/Windows/Fonts/simhei.ttf",     # 黑体
        "C:/Windows/Fonts/simsun.ttc",     # 宋体
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    
    # 回退到默认字体
    return ImageFont.load_default()


def create_gradient_background(size, color1, color2):
    """创建渐变背景"""
    img = Image.new('RGB', size)
    draw = ImageDraw.Draw(img)
    
    width, height = size
    for y in range(height):
        ratio = y / height
        r = int(color1[0] + (color2[0] - color1[0]) * ratio)
        g = int(color1[1] + (color2[1] - color1[1]) * ratio)
        b = int(color1[2] + (color2[2] - color1[2]) * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    return img


def draw_title_slide(content, idx):
    """绘制标题页"""
    img = create_gradient_background((WIDTH, HEIGHT), content['gradient'][0], content['gradient'][1])
    draw = ImageDraw.Draw(img)
    
    # 主标题（渐变效果用不同颜色模拟）
    title_font = get_font(90, bold=True)
    subtitle_font = get_font(42)
    info_font = get_font(34)
    
    # 绘制标题
    title = content['title']
    bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = bbox[2] - bbox[0]
    x = (WIDTH - title_width) // 2
    y = HEIGHT // 3
    
    # 使用青色绘制标题
    draw.text((x, y), title, font=title_font, fill=COLORS['cyan'])
    
    # 副标题
    subtitle = content['subtitle']
    bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    sub_width = bbox[2] - bbox[0]
    x = (WIDTH - sub_width) // 2
    y += 150
    draw.text((x, y), subtitle, font=subtitle_font, fill=COLORS['light_blue'])
    
    # 信息文本
    info = content['info']
    bbox = draw.textbbox((0, 0), info, font=info_font)
    info_width = bbox[2] - bbox[0]
    x = (WIDTH - info_width) // 2
    y += 100
    draw.text((x, y), info, font=info_font, fill=COLORS['green'])
    
    return img


def draw_bullets_slide(content, idx):
    """绘制项目符号页"""
    img = create_gradient_background((WIDTH, HEIGHT), content['gradient'][0], content['gradient'][1])
    draw = ImageDraw.Draw(img)
    
    title_font = get_font(60, bold=True)
    bullet_font = get_font(38)
    
    # 标题
    title = content['title']
    draw.text((100, 80), title, font=title_font, fill=COLORS['cyan'])
    
    # 项目列表
    y = 200
    for bullet in content['bullets']:
        # 高亮关键词处理
        if '海量' in bullet or '数周' in bullet or '专业' in bullet or '耗时' in bullet or '可重复' in bullet:
            parts = bullet.split('，')
            if len(parts) == 2:
                draw.text((120, y), f"▸ {parts[0]}，", font=bullet_font, fill=COLORS['light_blue'])
                # 计算第一部分宽度并绘制高亮部分
                text_bbox = draw.textbbox((120, y), f"▸ {parts[0]}，", font=bullet_font)
                x_highlight = text_bbox[2] + 10
                draw.text((x_highlight, y), parts[1], font=bullet_font, fill=COLORS['cyan'])
            else:
                draw.text((120, y), f"▸ {bullet}", font=bullet_font, fill=COLORS['light_blue'])
        else:
            draw.text((120, y), f"▸ {bullet}", font=bullet_font, fill=COLORS['light_blue'])
        
        y += 70
    
    return img


def draw_cards_slide(content, idx):
    """绘制卡片页"""
    img = create_gradient_background((WIDTH, HEIGHT), content['gradient'][0], content['gradient'][1])
    draw = ImageDraw.Draw(img)
    
    title_font = get_font(60, bold=True)
    card_title_font = get_font(36, bold=True)
    card_text_font = get_font(28)
    
    # 标题
    title = content['title']
    draw.text((100, 60), title, font=title_font, fill=COLORS['cyan'])
    
    # 卡片网格 (2x2)
    card_width = 700
    card_height = 280
    margin = 50
    start_x = (WIDTH - 2 * card_width - margin) // 2
    start_y = 180
    
    for i, (card_title, card_text) in enumerate(content['cards']):
        row = i // 2
        col = i % 2
        
        x = start_x + col * (card_width + margin)
        y = start_y + row * (card_height + margin)
        
        # 卡片背景
        draw.rounded_rectangle(
            [(x, y), (x + card_width, y + card_height)],
            radius=20,
            fill=(0, 100, 150, 128),
            outline=COLORS['cyan'],
            width=3
        )
        
        # 卡片标题
        draw.text((x + 25, y + 25), card_title, font=card_title_font, fill=COLORS['cyan'])
        
        # 卡片内容
        draw.text((x + 25, y + 85), card_text, font=card_text_font, fill=COLORS['light_blue'])
    
    return img


def draw_code_slide(content, idx):
    """绘制代码页"""
    img = create_gradient_background((WIDTH, HEIGHT), content['gradient'][0], content['gradient'][1])
    draw = ImageDraw.Draw(img)
    
    title_font = get_font(60, bold=True)
    code_font = get_font(30)
    
    # 标题
    title = content['title']
    draw.text((100, 80), title, font=title_font, fill=COLORS['cyan'])
    
    # 代码框背景
    code_box_x = 200
    code_box_y = 200
    code_box_w = 1520
    code_box_h = 500
    
    draw.rounded_rectangle(
        [(code_box_x, code_box_y), (code_box_x + code_box_w, code_box_y + code_box_h)],
        radius=15,
        fill=COLORS['dark_bg'],
        outline=(51, 51, 51),
        width=2
    )
    
    # 代码行
    y = code_box_y + 40
    for line, line_type in content['code']:
        if line_type == 'prompt':
            color = COLORS['green']
        else:
            color = COLORS['cyan']
        
        draw.text((code_box_x + 35, y), line, font=code_font, fill=color)
        y += 60
    
    return img


def draw_metrics_slide(content, idx):
    """绘制指标页"""
    img = create_gradient_background((WIDTH, HEIGHT), content['gradient'][0], content['gradient'][1])
    draw = ImageDraw.Draw(img)
    
    title_font = get_font(60, bold=True)
    metric_num_font = get_font(90, bold=True)
    metric_label_font = get_font(28)
    bullet_font = get_font(36)
    
    # 标题
    title = content['title']
    draw.text((100, 60), title, font=title_font, fill=COLORS['cyan'])
    
    # 指标卡片
    metrics_start_x = (WIDTH - 4 * 250 - 3 * 60) // 2
    metrics_y = 170
    
    for i, (num, label) in enumerate(content['metrics']):
        x = metrics_start_x + i * (250 + 60)
        
        # 数字
        num_bbox = draw.textbbox((0, 0), num, font=metric_num_font)
        num_width = num_bbox[2] - num_bbox[0]
        draw.text(((250 - num_width) // 2 + x, metrics_y), num, font=metric_num_font, fill=COLORS['purple'])
        
        # 标签
        label_bbox = draw.textbbox((0, 0), label, font=metric_label_font)
        label_width = label_bbox[2] - label_bbox[0]
        draw.text(((250 - label_width) // 2 + x, metrics_y + 110), label, font=metric_label_font, fill=COLORS['light_blue'])
    
    # 底部项目
    y = 450
    for bullet in content['bullets']:
        if '→' in bullet:
            parts = bullet.split('→')
            draw.text((200, y), f"▸ {parts[0].strip()} → ", font=bullet_font, fill=COLORS['light_blue'])
            
            # 计算位置并绘制高亮部分
            prefix = f"▸ {parts[0].strip()} → "
            prefix_bbox = draw.textbbox((200, y), prefix, font=bullet_font)
            x_highlight = prefix_bbox[2] + 10
            draw.text((x_highlight, y), parts[1].strip(), font=bullet_font, fill=COLORS['cyan'])
        else:
            highlight_word = None
            for word in ['100%', '开源']:
                if word in bullet:
                    highlight_word = word
                    break
            
            if highlight_word:
                parts = bullet.split(highlight_word)
                draw.text((200, y), f"▸ {parts[0]}", font=bullet_font, fill=COLORS['light_blue'])
                
                prefix = f"▸ {parts[0]}"
                prefix_bbox = draw.textbbox((200, y), prefix, font=bullet_font)
                x_highlight = prefix_bbox[2]
                draw.text((x_highlight, y), highlight_word, font=bullet_font, fill=COLORS['cyan'])
                
                if len(parts) > 1:
                    after_bbox = draw.textbbox((0, 0), highlight_word, font=bullet_font)
                    x_after = x_highlight + (after_bbox[2] - after_bbox[0])
                    draw.text((x_after, y), parts[1], font=bullet_font, fill=COLORS['light_blue'])
            else:
                draw.text((200, y), f"▸ {bullet}", font=bullet_font, fill=COLORS['light_blue'])
        
        y += 65
    
    return img


def draw_team_slide(content, idx):
    """绘制团队页"""
    img = create_gradient_background((WIDTH, HEIGHT), content['gradient'][0], content['gradient'][1])
    draw = ImageDraw.Draw(img)
    
    title_font = get_font(60, bold=True)
    name_font = get_font(42, bold=True)
    role_font = get_font(28)
    contact_font = get_font(28)
    
    # 标题
    title = content['title']
    draw.text((100, 80), title, font=title_font, fill=COLORS['cyan'])
    
    # 团队成员
    team_start_x = (WIDTH - 3 * 300 - 2 * 80) // 2
    team_y = 220
    
    for i, (name, role) in enumerate(content['team']):
        x = team_start_x + i * (300 + 80)
        
        # 姓名
        name_bbox = draw.textbbox((0, 0), name, font=name_font)
        name_width = name_bbox[2] - name_bbox[0]
        draw.text(((300 - name_width) // 2 + x, team_y), name, font=name_font, fill=COLORS['cyan'])
        
        # 职位
        role_bbox = draw.textbbox((0, 0), role, font=role_font)
        role_width = role_bbox[2] - role_bbox[0]
        draw.text(((300 - role_width) // 2 + x, team_y + 65), role, font=role_font, fill=COLORS['light_blue'])
    
    # 联系方式
    contact_y = 420
    for contact in content['contact']:
        if 'GitHub' in contact:
            color = COLORS['green']
        else:
            color = COLORS['light_blue']
        
        contact_bbox = draw.textbbox((0, 0), contact, font=contact_font)
        contact_width = contact_bbox[2] - contact_bbox[0]
        draw.text(((WIDTH - contact_width) // 2, contact_y), contact, font=contact_font, fill=color)
        contact_y += 45
    
    return img


def add_subtitle_bar(img, subtitle_text):
    """添加底部字幕栏"""
    # 创建半透明黑色条
    bar_height = 120
    overlay = Image.new('RGBA', (WIDTH, bar_height), (0, 0, 0, 230))
    
    # 将原图转换为RGBA
    img_rgba = img.convert('RGBA')
    
    # 粘贴字幕条到底部
    img_rgba.paste(overlay, (0, HEIGHT - bar_height))
    
    # 在字幕条上添加文字
    draw = ImageDraw.Draw(img_rgba)
    subtitle_font = get_font(28)
    
    # 计算文字位置（居中）
    text_bbox = draw.textbbox((0, 0), subtitle_text, font=subtitle_font)
    text_width = text_bbox[2] - text_bbox[0]
    x = (WIDTH - text_width) // 2
    y = HEIGHT - bar_height + (bar_height - 40) // 2
    
    # 添加文字阴影效果
    draw.text((x+2, y+2), subtitle_text, font=subtitle_font, fill=(0, 0, 0, 200))
    draw.text((x, y), subtitle_text, font=subtitle_font, fill=(255, 255, 255, 255))
    
    return img_rgba


def generate_video():
    """生成完整的Demo视频"""
    print("=" * 60)
    print("BioAgent Demo Video Generator")
    print("=" * 60)
    
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    clips = []
    
    print("\n正在生成幻灯片...")
    
    for idx, (content, duration, subtitle) in enumerate(zip(SLIDES_CONTENT, DURATION_PER_SLIDE, SUBTITLES)):
        print(f"  [{idx+1}/{len(SLIDES_CONTENT)}] 正在生成第{idx+1}页: {content['title'][:20]}...")
        
        # 根据类型绘制不同的幻灯片
        slide_type = content.get('type', 'bullets')
        
        if slide_type == 'title':
            img = draw_title_slide(content, idx)
        elif slide_type == 'cards':
            img = draw_cards_slide(content, idx)
        elif slide_type == 'code':
            img = draw_code_slide(content, idx)
        elif slide_type == 'metrics':
            img = draw_metrics_slide(content, idx)
        elif slide_type == 'team':
            img = draw_team_slide(content, idx)
        else:
            img = draw_bullets_slide(content, idx)
        
        # 添加字幕栏
        img_with_subtitle = add_subtitle_bar(img, subtitle)
        
        # 保存临时图像（用于调试）
        temp_path = os.path.join(OUTPUT_DIR, f'temp_slide_{idx}.png')
        img_with_subtitle.convert('RGB').save(temp_path)
        
        # 创建视频片段
        clip = ImageClip(temp_path).set_duration(duration)
        clips.append(clip)
        
        print(f"      ✓ 完成 ({duration}秒)")
    
    print("\n正在合成视频...")
    
    # 合并所有片段
    final_clip = concatenate_videoclips(clips, method="compose")
    
    # 设置输出参数
    final_clip = final_clip.set_fps(FPS)
    
    # 导出视频
    print(f"\n正在导出视频到: {OUTPUT_FILE}")
    print("这可能需要几分钟时间，请耐心等待...")
    
    final_clip.write_videofile(
        OUTPUT_FILE,
        fps=FPS,
        codec='libx264',
        audio=False,
        preset='medium',
        threads=4,
        logger=None  # 减少日志输出
    )
    
    # 清理临时文件
    print("\n正在清理临时文件...")
    for idx in range(len(SLIDES_CONTENT)):
        temp_path = os.path.join(OUTPUT_DIR, f'temp_slide_{idx}.png')
        if os.path.exists(temp_path):
            os.remove(temp_path)
    
    # 关闭clip释放资源
    final_clip.close()
    
    print("\n" + "=" * 60)
    print("✅ 视频生成完成!")
    print("=" * 60)
    print(f"\n输出文件: {OUTPUT_FILE}")
    print(f"分辨率: {WIDTH}x{HEIGHT}")
    print(f"时长: {sum(DURATION_PER_SLIDE)} 秒 ({sum(DURATION_PER_SLIDE)/60:.1f} 分钟)")
    print(f"帧率: {FPS} FPS")
    print("\n视频已准备就绪，可以直接提交到比赛！")
    
    return OUTPUT_FILE


if __name__ == "__main__":
    try:
        output_file = generate_video()
        print(f"\n🎉 成功! 视频已保存至: {output_file}")
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)