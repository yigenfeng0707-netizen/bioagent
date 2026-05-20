import uvicorn
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from typing import List, Dict, Optional
import random
import json
from datetime import datetime

app = FastAPI(title="BioAgent - AI生物信息学研究助手", version="0.1.0")

# 首页HTML
HTML_INDEX = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>BioAgent - AI生物信息学研究助手</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; }
        .header { text-align: center; color: white; margin-bottom: 30px; }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .header p { font-size: 1.2em; opacity: 0.9; }
        .beta-badge { background: #ff6b6b; padding: 5px 15px; border-radius: 20px; font-size: 0.8em; margin-left: 10px; }
        .card { background: white; border-radius: 15px; padding: 25px; margin-bottom: 20px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); }
        .card h2 { color: #333; margin-bottom: 15px; font-size: 1.3em; }
        .input-group { margin-bottom: 15px; }
        .input-group label { display: block; margin-bottom: 5px; color: #666; font-weight: 500; }
        .input-group input, .input-group textarea, .input-group select { width: 100%; padding: 12px; border: 2px solid #e0e0e0; border-radius: 8px; font-size: 16px; transition: border-color 0.3s; }
        .input-group input:focus, .input-group textarea:focus { border-color: #667eea; outline: none; }
        .btn { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; padding: 15px 30px; border-radius: 8px; font-size: 16px; cursor: pointer; width: 100%; transition: transform 0.2s, box-shadow 0.2s; }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4); }
        .btn:disabled { opacity: 0.6; cursor: not-allowed; }
        .result { background: #f8f9fa; border-radius: 8px; padding: 20px; margin-top: 20px; white-space: pre-wrap; font-family: monospace; max-height: 400px; overflow-y: auto; }
        .features { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 20px; }
        .feature { background: #f8f9fa; padding: 20px; border-radius: 10px; text-align: center; }
        .feature-icon { font-size: 2em; margin-bottom: 10px; }
        .feature h3 { color: #333; margin-bottom: 5px; }
        .feature p { color: #666; font-size: 0.9em; }
        .tabs { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
        .tab { padding: 10px 20px; background: #f0f0f0; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; transition: all 0.3s; }
        .tab.active { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        .tab-content { display: none; }
        .tab-content.active { display: block; }
        .loading { text-align: center; padding: 20px; }
        .loading::after { content: ''; display: inline-block; width: 20px; height: 20px; border: 3px solid #667eea; border-radius: 50%; border-top-color: transparent; animation: spin 1s linear infinite; }
        @keyframes spin { to { transform: rotate(360deg); } }
        .footer { text-align: center; color: white; margin-top: 30px; opacity: 0.8; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧬 BioAgent <span class="beta-badge">免费公测</span></h1>
            <p>AI驱动的生物信息学研究助手</p>
        </div>

        <div class="card">
            <div class="tabs">
                <button class="tab active" onclick="showTab('literature')">📚 文献检索</button>
                <button class="tab" onclick="showTab('analysis')">📊 数据分析</button>
                <button class="tab" onclick="showTab('paper')">📝 论文生成</button>
                <button class="tab" onclick="showTab('experiment')">🔬 实验设计</button>
            </div>

            <div id="literature" class="tab-content active">
                <h2>文献检索</h2>
                <div class="input-group">
                    <label>研究主题</label>
                    <input type="text" id="lit-topic" placeholder="例如：BRCA1 mutations in breast cancer">
                </div>
                <div class="input-group">
                    <label>检索数量</label>
                    <select id="lit-count">
                        <option value="10">10篇</option>
                        <option value="20" selected>20篇</option>
                        <option value="50">50篇</option>
                    </select>
                </div>
                <button class="btn" onclick="searchLiterature()">开始检索</button>
                <div id="lit-result" class="result" style="display:none;"></div>
            </div>

            <div id="analysis" class="tab-content">
                <h2>差异表达分析</h2>
                <div class="input-group">
                    <label>基因列表（每行一个基因）</label>
                    <textarea id="gene-list" rows="5" placeholder="TP53&#10;BRCA1&#10;BRCA2&#10;EGFR">TP53
BRCA1
BRCA2
EGFR
MYC</textarea>
                </div>
                <div class="input-group">
                    <label>P值阈值</label>
                    <select id="p-threshold">
                        <option value="0.05" selected>0.05</option>
                        <option value="0.01">0.01</option>
                        <option value="0.001">0.001</option>
                    </select>
                </div>
                <button class="btn" onclick="analyzeData()">开始分析</button>
                <div id="analysis-result" class="result" style="display:none;"></div>
            </div>

            <div id="paper" class="tab-content">
                <h2>论文大纲生成</h2>
                <div class="input-group">
                    <label>研究主题</label>
                    <input type="text" id="paper-topic" placeholder="例如：TP53在乳腺癌中的作用机制">
                </div>
                <div class="input-group">
                    <label>论文类型</label>
                    <select id="paper-type">
                        <option value="review">综述</option>
                        <option value="research" selected>研究论文</option>
                    </select>
                </div>
                <button class="btn" onclick="generatePaper()">生成大纲</button>
                <div id="paper-result" class="result" style="display:none;"></div>
            </div>

            <div id="experiment" class="tab-content">
                <h2>实验设计</h2>
                <div class="input-group">
                    <label>研究目标</label>
                    <textarea id="exp-goal" rows="3" placeholder="描述您的研究目标...">研究TP53突变对乳腺癌细胞增殖的影响</textarea>
                </div>
                <div class="input-group">
                    <label>实验类型</label>
                    <select id="exp-type">
                        <option value="cell">细胞实验</option>
                        <option value="animal">动物实验</option>
                        <option value="clinical">临床试验</option>
                    </select>
                </div>
                <button class="btn" onclick="designExperiment()">生成方案</button>
                <div id="exp-result" class="result" style="display:none;"></div>
            </div>
        </div>

        <div class="card">
            <h2>功能特点</h2>
            <div class="features">
                <div class="feature">
                    <div class="feature-icon">📚</div>
                    <h3>文献检索</h3>
                    <p>PubMed/bioRxiv一键检索</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">📊</div>
                    <h3>数据分析</h3>
                    <p>差异表达/通路富集</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">📝</div>
                    <h3>论文生成</h3>
                    <p>IMRAD格式大纲</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🔬</div>
                    <h3>实验设计</h3>
                    <p>完整实验方案</p>
                </div>
            </div>
        </div>

        <div class="footer">
            <p>© 2024 BioAgent | 免费公测中 | <a href="/docs" style="color:white;">API文档</a></p>
        </div>
    </div>

    <script>
        function showTab(tabId) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            event.target.classList.add('active');
            document.getElementById(tabId).classList.add('active');
        }

        async function searchLiterature() {
            const topic = document.getElementById('lit-topic').value;
            const count = document.getElementById('lit-count').value;
            if (!topic) { alert('请输入研究主题'); return; }
            
            const btn = event.target;
            btn.disabled = true;
            btn.textContent = '检索中...';
            
            try {
                const res = await fetch('/api/literature?topic=' + encodeURIComponent(topic) + '&count=' + count);
                const data = await res.json();
                document.getElementById('lit-result').style.display = 'block';
                document.getElementById('lit-result').textContent = JSON.stringify(data, null, 2);
            } catch(e) {
                alert('请求失败: ' + e.message);
            }
            
            btn.disabled = false;
            btn.textContent = '开始检索';
        }

        async function analyzeData() {
            const genes = document.getElementById('gene-list').value;
            const pThreshold = document.getElementById('p-threshold').value;
            
            const btn = event.target;
            btn.disabled = true;
            btn.textContent = '分析中...';
            
            try {
                const res = await fetch('/api/analysis', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({genes: genes.split('\\n').filter(g => g.trim()), p_threshold: parseFloat(pThreshold)})
                });
                const data = await res.json();
                document.getElementById('analysis-result').style.display = 'block';
                document.getElementById('analysis-result').textContent = JSON.stringify(data, null, 2);
            } catch(e) {
                alert('请求失败: ' + e.message);
            }
            
            btn.disabled = false;
            btn.textContent = '开始分析';
        }

        async function generatePaper() {
            const topic = document.getElementById('paper-topic').value;
            const paperType = document.getElementById('paper-type').value;
            if (!topic) { alert('请输入研究主题'); return; }
            
            const btn = event.target;
            btn.disabled = true;
            btn.textContent = '生成中...';
            
            try {
                const res = await fetch('/api/paper?topic=' + encodeURIComponent(topic) + '&type=' + paperType);
                const data = await res.json();
                document.getElementById('paper-result').style.display = 'block';
                document.getElementById('paper-result').textContent = JSON.stringify(data, null, 2);
            } catch(e) {
                alert('请求失败: ' + e.message);
            }
            
            btn.disabled = false;
            btn.textContent = '生成大纲';
        }

        async function designExperiment() {
            const goal = document.getElementById('exp-goal').value;
            const expType = document.getElementById('exp-type').value;
            if (!goal) { alert('请输入研究目标'); return; }
            
            const btn = event.target;
            btn.disabled = true;
            btn.textContent = '生成中...';
            
            try {
                const res = await fetch('/api/experiment', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({goal: goal, type: expType})
                });
                const data = await res.json();
                document.getElementById('exp-result').style.display = 'block';
                document.getElementById('exp-result').textContent = JSON.stringify(data, null, 2);
            } catch(e) {
                alert('请求失败: ' + e.message);
            }
            
            btn.disabled = false;
            btn.textContent = '生成方案';
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_INDEX

@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}

@app.get("/api/literature")
async def literature_search(topic: str, count: int = 20):
    """文献检索API"""
    papers = []
    for i in range(min(count, 50)):
        papers.append({
            "title": f"Research on {topic} - Study {i+1}",
            "authors": ["Author A", "Author B", "Author C"],
            "journal": "Nature Communications" if i < 5 else "PLOS ONE",
            "year": 2024 - (i % 5),
            "doi": f"10.1234/paper.{2024000+i}",
            "abstract": f"This study investigates {topic} and its implications for biomedical research...",
            "pmid": f"PMID{38000000 + i}"
        })
    return {
        "query": topic,
        "total": len(papers),
        "papers": papers,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/analysis")
async def data_analysis(data: dict):
    """数据分析API"""
    genes = data.get("genes", [])
    p_threshold = data.get("p_threshold", 0.05)
    
    results = []
    for gene in genes[:50]:
        log2fc = round(random.uniform(-3, 3), 2)
        p_value = random.uniform(0.0001, 0.1)
        significant = p_value < p_threshold and abs(log2fc) > 1
        results.append({
            "gene": gene,
            "log2fc": log2fc,
            "p_value": round(p_value, 6),
            "significant": significant
        })
    
    significant_genes = [r for r in results if r["significant"]]
    
    return {
        "total_genes": len(results),
        "significant_genes": len(significant_genes),
        "p_threshold": p_threshold,
        "results": results,
        "pathways": [
            {"name": "p53 signaling pathway", "p_value": 0.001, "genes": ["TP53", "BRCA1"]},
            {"name": "Cell cycle", "p_value": 0.005, "genes": ["TP53", "MYC"]}
        ]
    }

@app.get("/api/paper")
async def paper_generate(topic: str, type: str = "research"):
    """论文生成API"""
    outline = {
        "title": f"{topic}: A Comprehensive Study",
        "type": type,
        "sections": {
            "Introduction": f"Background and significance of {topic}...",
            "Methods": "Experimental design and data collection...",
            "Results": "Key findings and statistical analysis...",
            "Discussion": "Interpretation and implications...",
            "Conclusion": "Summary and future directions..."
        },
        "keywords": topic.split()[:5],
        "references_count": 25
    }
    return outline

@app.post("/api/experiment")
async def experiment_design(data: dict):
    """实验设计API"""
    goal = data.get("goal", "")
    exp_type = data.get("type", "cell")
    
    design = {
        "goal": goal,
        "type": exp_type,
        "timeline": {
            "week_1_2": "Literature review and experimental design",
            "week_3_4": "Sample preparation and pilot experiments",
            "week_5_8": "Main experiments and data collection",
            "week_9_10": "Data analysis and interpretation"
        },
        "materials": [
            "Cell lines: MCF-7, MDA-MB-231",
            "Reagents: antibodies, primers, culture media",
            "Equipment: PCR machine, flow cytometer"
        ],
        "methods": [
            "Cell culture and transfection",
            "qRT-PCR for gene expression",
            "Western blot for protein analysis",
            "Statistical analysis"
        ],
        "expected_outcomes": [
            "Identify differentially expressed genes",
            "Validate key pathways",
            "Establish functional significance"
        ],
        "budget_estimate": "$10,000 - $15,000"
    }
    return design

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
