"""
自动生成带语音讲解的Demo视频 (MP4格式)
使用Edge TTS生成中文语音，moviepy合成视频
"""

import asyncio
import edge_tts
import os
from pathlib import Path

# 定义每页的内容和语音文本
slides = [
    {
        "title": "🧬 BioAgent",
        "subtitle": "自主AI生物信息学研究智能体",
        "text": "大家好！我是来自Team BioAgent的冯亦根。今天我向大家展示我们的参赛作品——BioAgent，一个用于生物信息学研究的自主AI智能体系统。",
        "duration": 20,
        "bg_color": "#0a0e27"
    },
    {
        "title": "🎯 研究挑战",
        "content": [
            "生物医学研究产生海量数据，分析复杂",
            "文献综述需要数周甚至数月时间",
            "数据分析需要专业编程技能",
            "论文撰写耗时且易出错",
            "计算生物学面临可重复性危机"
        ],
        "text": "在生物信息学研究中，研究人员需要花费大量时间进行文献检索、数据分析和论文撰写。我们的BioAgent系统通过AI技术，将整个研究流程从数周缩短到数小时。",
        "duration": 30,
        "bg_color": "#1a1f4d"
    },
    {
        "title": "💡 解决方案",
        "content": [
            "📚 文献检索Agent - 自动搜索PubMed、bioRxiv、arXiv",
            "📊 数据分析Agent - 差异表达、通路富集、网络分析",
            "📝 论文撰写Agent - 生成IMRAD格式学术论文",
            "🔬 实验设计Agent - 创建验证实验方案"
        ],
        "text": "BioAgent包含四个核心模块：文献检索Agent自动搜索PubMed、bioRxiv和arXiv数据库；数据分析Agent执行差异表达分析、通路富集和网络分析；论文撰写Agent自动生成学术论文；实验设计Agent创建验证方案。",
        "duration": 30,
        "bg_color": "#2d1b69"
    },
    {
        "title": "🚀 运行演示",
        "content": [
            "输入主题: BRCA1 mutations in breast cancer",
            "✓ 文献检索: 57篇论文分析",
            "✓ 数据分析: 23个显著基因",
            "✓ 论文生成: 3200字完整论文",
            "✓ 实验设计: 完整验证方案"
        ],
        "text": "让我们看一个实际案例。输入研究主题BRCA1突变与乳腺癌，BioAgent自动检索57篇相关文献，识别23个显著差异表达基因，发现5条关键信号通路，并生成完整的学术论文。",
        "duration": 30,
        "bg_color": "#0a0e27"
    },
    {
        "title": "📈 结果与创新",
        "content": [
            "127+ 文献分析/主题",
            "23 显著基因识别",
            "5 关键通路发现",
            "4 AI智能体协同工作",
            "研究周期: 数周 → 数小时",
            "100%可重复分析流程，开源且免费使用"
        ],
        "text": "BioAgent的创新在于将AI智能体技术完整应用于科研流程，实现了真正的自动化研究。系统开源、可复现，显著降低了生物信息学研究的门槛。",
        "duration": 30,
        "bg_color": "#1a1f4d"
    },
    {
        "title": "👥 Team BioAgent",
        "content": [
            "冯亦根 - 项目负责人与架构设计",
            "徐浙君 - 算法开发",
            "冯思涵 - 数据分析与验证",
            "GitHub: github.com/yigenfeng/bioagent",
            "Email: yigen.feng0707@gmail.com"
        ],
        "text": "我们的团队由冯亦根、徐浙君和冯思涵组成。感谢智源大会提供这个平台，BioAgent致力于推动AI辅助科学研究的新范式。谢谢！",
        "duration": 20,
        "bg_color": "#2d1b69"
    }
]

async def generate_audio():
    """生成所有语音文件"""
    output_dir = Path("assets/audio")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("🎤 正在生成语音文件...")
    
    for i, slide in enumerate(slides, 1):
        output_file = output_dir / f"slide_{i}.mp3"
        
        if output_file.exists():
            print(f"  ✓ 第{i}页语音已存在")
            continue
        
        print(f"  生成第{i}页语音...")
        communicate = edge_tts.Communicate(slide["text"], "zh-CN-YunxiNeural", rate="+10%")
        
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]
        
        with open(output_file, "wb") as f:
            f.write(audio_data)
        
        print(f"  ✓ 第{i}页语音生成完成")
    
    print("\n✅ 所有语音文件生成完成！")
    return output_dir

if __name__ == "__main__":
    print("=" * 60)
    print("BioAgent Demo视频生成器")
    print("=" * 60)
    print()
    asyncio.run(generate_audio())
    print()
    print("下一步：使用moviepy合成视频")
    print("运行命令：python create_video_final.py")
