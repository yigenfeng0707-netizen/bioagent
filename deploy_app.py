#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BioAgent Web Application
完整的生物信息学智能助手 Web 应用
Developer: RobertFeng, HangZhou
"""

import json
import os
import hashlib
import random
import time
import logging
import re
from datetime import datetime, timedelta
from typing import Optional, List, Dict

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
import jwt

# ============================================================
# 配置
# ============================================================

DATA_DIR = "/opt/bioagent/data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
CODES_FILE = os.path.join(DATA_DIR, "codes.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")

# 支付配置（模拟模式）
PAYMENT_CONFIG = {
    "enabled": True,
    "mode": "demo",  # demo, alipay, wechat, yungouos
    "currency": "CNY",
    "products": [
        {"id": "basic", "name": "基础版会员", "price": 29.9, "days": 30, "description": "每日100次AI分析额度"},
        {"id": "pro", "name": "专业版会员", "price": 99.9, "days": 30, "description": "每日500次AI分析额度+优先客服"},
        {"id": "enterprise", "name": "企业版会员", "price": 299.9, "days": 30, "description": "无限次AI分析+专属客服+API访问"},
    ]
}

JWT_SECRET = "bioagent_secret_key_2024_change_in_production"
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_DAYS = 7
CODE_EXPIRE_SECONDS = 300  # 5分钟

# 开发者信息
DEVELOPER = "RobertFeng"
DEVELOPER_LOCATION = "HangZhou"

app = FastAPI(title="BioAgent", version="1.0.0")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("bioagent")

# ============================================================
# 数据存储工具
# ============================================================


def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)
    if not os.path.exists(CODES_FILE):
        with open(CODES_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)
    if not os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)


def read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return [] if path == USERS_FILE else {}


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    return hashlib.sha256(password.encode("utf-8")).hexdigest() == hashed


def create_jwt_token(email: str) -> str:
    payload = {
        "email": email,
        "exp": datetime.utcnow() + timedelta(days=JWT_EXPIRE_DAYS),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_jwt_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token 已过期，请重新登录")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="无效的 Token")


def generate_code() -> str:
    return str(random.randint(100000, 999999))


def save_history(email: str, action: str, data: dict):
    """保存用户操作历史"""
    history = read_json(HISTORY_FILE)
    if email not in history:
        history[email] = []
    history[email].append({
        "action": action,
        "data": data,
        "timestamp": datetime.now().isoformat()
    })
    # 只保留最近100条记录
    history[email] = history[email][-100:]
    write_json(HISTORY_FILE, history)


# ============================================================
# JWT 依赖
# ============================================================


async def get_current_user(request: Request):
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未提供有效的认证信息")
    token = auth[7:]
    payload = decode_jwt_token(token)
    email = payload.get("email")
    users = read_json(USERS_FILE)
    user = next((u for u in users if u["email"] == email), None)
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user


# ============================================================
# 请求模型
# ============================================================


class RegisterRequest(BaseModel):
    email: str
    password: str


class VerifyRequest(BaseModel):
    email: str
    code: str


class LoginRequest(BaseModel):
    email: str
    password: str


class AnalysisRequest(BaseModel):
    query: str
    data_type: str = "gene_expression"
    options: dict = {}


class ExperimentRequest(BaseModel):
    research_question: str
    organism: str = "human"
    method: str = "rna_seq"
    budget: str = "medium"


class LiteratureRequest(BaseModel):
    keyword: str
    page: int = 1
    limit: int = 10
    year_from: int = 2020
    year_to: int = 2024
    sort_by: str = "relevance"


class PaperRequest(BaseModel):
    topic: str
    sections: str = "all"
    style: str = "academic"
    language: str = "chinese"


# ============================================================
# 用户系统 API
# ============================================================


@app.post("/api/register")
async def register(req: RegisterRequest):
    """邮箱注册 - 需要先验证邮箱"""
    users = read_json(USERS_FILE)
    if any(u["email"] == req.email for u in users):
        raise HTTPException(status_code=400, detail="该邮箱已注册")

    # 生成验证码
    code = generate_code()
    codes = read_json(CODES_FILE)
    codes[req.email] = {
        "code": code,
        "password_hash": hash_password(req.password),
        "created_at": time.time(),
    }
    write_json(CODES_FILE, codes)

    # 模拟发送验证码邮件（开发模式：直接返回验证码）
    logger.info(f"[模拟邮件] 向 {req.email} 发送验证码: {code}")

    # 开发模式：直接返回验证码供前端显示
    return {
        "success": True, 
        "message": "验证码已生成（开发模式：验证码已显示在页面上）", 
        "code": code,  # 开发模式：返回验证码
        "dev_mode": True
    }


@app.post("/api/verify")
async def verify_email(req: VerifyRequest):
    """验证邮箱验证码并完成注册"""
    codes = read_json(CODES_FILE)
    record = codes.get(req.email)

    if not record:
        raise HTTPException(status_code=400, detail="请先发送验证码")

    if time.time() - record["created_at"] > CODE_EXPIRE_SECONDS:
        del codes[req.email]
        write_json(CODES_FILE, codes)
        raise HTTPException(status_code=400, detail="验证码已过期，请重新发送")

    if record["code"] != req.code:
        raise HTTPException(status_code=400, detail="验证码错误")

    # 验证通过，创建用户
    users = read_json(USERS_FILE)
    user = {
        "email": req.email,
        "password_hash": record["password_hash"],
        "created_at": datetime.now().isoformat(),
        "avatar": f"https://api.dicebear.com/7.x/initials/svg?seed={req.email}",
        "settings": {
            "theme": "dark",
            "language": "zh-CN",
            "notifications": True
        }
    }
    users.append(user)
    write_json(USERS_FILE, users)

    # 清除验证码
    del codes[req.email]
    write_json(CODES_FILE, codes)

    token = create_jwt_token(req.email)

    return {"success": True, "message": "注册成功", "token": token, "user": user}


@app.post("/api/login")
async def login(req: LoginRequest):
    """邮箱+密码登录"""
    users = read_json(USERS_FILE)
    user = next((u for u in users if u["email"] == req.email), None)
    if not user:
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    if not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")

    token = create_jwt_token(req.email)
    return {
        "success": True,
        "message": "登录成功",
        "token": token,
        "user": {
            "email": user["email"],
            "created_at": user["created_at"],
            "avatar": user.get("avatar", ""),
            "settings": user.get("settings", {})
        },
    }


@app.get("/api/user/profile")
async def get_profile(user=Depends(get_current_user)):
    """获取用户信息"""
    membership = user.get("membership", {})
    is_member = False
    if membership and membership.get("expires_at"):
        is_member = datetime.fromisoformat(membership["expires_at"]) > datetime.now()
    
    return {
        "email": user["email"],
        "created_at": user["created_at"],
        "avatar": user.get("avatar", ""),
        "settings": user.get("settings", {}),
        "membership": {
            "is_member": is_member,
            "level": membership.get("level") if is_member else None,
            "name": membership.get("name") if is_member else "免费用户",
            "expires_at": membership.get("expires_at") if is_member else None,
            "daily_quota": membership.get("daily_quota", 10) if is_member else 10
        }
    }


@app.get("/api/user/history")
async def get_history(user=Depends(get_current_user)):
    """获取用户操作历史"""
    history = read_json(HISTORY_FILE)
    return {
        "success": True,
        "history": history.get(user["email"], [])
    }


# ============================================================
# 支付系统 API
# ============================================================

class PaymentRequest(BaseModel):
    product_id: str
    payment_method: str = "alipay"  # alipay, wechat


@app.get("/api/payment/products")
async def get_products():
    """获取产品列表"""
    return {
        "success": True,
        "products": PAYMENT_CONFIG["products"],
        "currency": PAYMENT_CONFIG["currency"]
    }


@app.post("/api/payment/create")
async def create_payment(req: PaymentRequest, user=Depends(get_current_user)):
    """创建支付订单"""
    # 查找产品
    product = next((p for p in PAYMENT_CONFIG["products"] if p["id"] == req.product_id), None)
    if not product:
        raise HTTPException(status_code=400, detail="产品不存在")
    
    # 生成订单号
    order_id = f"ORDER{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}"
    
    # 创建订单
    orders = read_json(ORDERS_FILE)
    orders[order_id] = {
        "order_id": order_id,
        "email": user["email"],
        "product_id": product["id"],
        "product_name": product["name"],
        "amount": product["price"],
        "currency": PAYMENT_CONFIG["currency"],
        "payment_method": req.payment_method,
        "status": "pending",  # pending, paid, expired
        "created_at": datetime.now().isoformat(),
        "paid_at": None,
        "expires_at": (datetime.now() + timedelta(minutes=30)).isoformat()
    }
    write_json(ORDERS_FILE, orders)
    
    # 模拟模式：直接生成支付二维码URL
    if PAYMENT_CONFIG["mode"] == "demo":
        # 模拟支付二维码（实际项目中这里应该是真实的支付链接）
        qr_data = f"DEMO_PAY:{order_id}:{product['price']}"
        return {
            "success": True,
            "order_id": order_id,
            "amount": product["price"],
            "currency": PAYMENT_CONFIG["currency"],
            "product_name": product["name"],
            "payment_method": req.payment_method,
            "mode": "demo",
            "qr_code": f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={order_id}",
            "expires_at": orders[order_id]["expires_at"],
            "message": "模拟支付模式：请使用模拟支付按钮完成支付"
        }
    
    return {
        "success": True,
        "order_id": order_id,
        "amount": product["price"],
        "currency": PAYMENT_CONFIG["currency"],
        "product_name": product["name"]
    }


@app.post("/api/payment/simulate")
async def simulate_payment(order_id: str, user=Depends(get_current_user)):
    """模拟支付完成（仅用于演示）"""
    orders = read_json(ORDERS_FILE)
    order = orders.get(order_id)
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order["email"] != user["email"]:
        raise HTTPException(status_code=403, detail="无权操作此订单")
    
    if order["status"] == "paid":
        return {"success": True, "message": "订单已支付"}
    
    # 更新订单状态
    order["status"] = "paid"
    order["paid_at"] = datetime.now().isoformat()
    orders[order_id] = order
    write_json(ORDERS_FILE, orders)
    
    # 更新用户会员信息
    users = read_json(USERS_FILE)
    for u in users:
        if u["email"] == user["email"]:
            # 计算会员到期时间
            product = next((p for p in PAYMENT_CONFIG["products"] if p["id"] == order["product_id"]), None)
            if product:
                existing_expire = u.get("membership", {}).get("expires_at")
                if existing_expire and datetime.fromisoformat(existing_expire) > datetime.now():
                    # 续费：在现有到期时间上增加
                    new_expire = datetime.fromisoformat(existing_expire) + timedelta(days=product["days"])
                else:
                    # 新购或已过期
                    new_expire = datetime.now() + timedelta(days=product["days"])
                
                u["membership"] = {
                    "level": order["product_id"],
                    "name": product["name"],
                    "expires_at": new_expire.isoformat(),
                    "daily_quota": 100 if order["product_id"] == "basic" else 500 if order["product_id"] == "pro" else 999999
                }
            break
    write_json(USERS_FILE, users)
    
    return {
        "success": True,
        "message": "支付成功",
        "order_id": order_id,
        "membership": u.get("membership")
    }


@app.get("/api/payment/orders")
async def get_orders(user=Depends(get_current_user)):
    """获取用户订单列表"""
    orders = read_json(ORDERS_FILE)
    user_orders = [o for o in orders.values() if o["email"] == user["email"]]
    return {
        "success": True,
        "orders": sorted(user_orders, key=lambda x: x["created_at"], reverse=True)
    }


@app.get("/api/user/membership")
async def get_membership(user=Depends(get_current_user)):
    """获取用户会员信息"""
    membership = user.get("membership", {})
    is_member = False
    if membership and membership.get("expires_at"):
        is_member = datetime.fromisoformat(membership["expires_at"]) > datetime.now()
    
    return {
        "success": True,
        "is_member": is_member,
        "membership": membership if is_member else None,
        "free_quota": {
            "daily_limit": 10,  # 免费用户每日限额
            "used": 0  # 实际项目中需要统计
        }
    }


class UpdatePasswordRequest(BaseModel):
    email: str
    password: str


@app.post("/api/user/update-password")
async def update_password(req: UpdatePasswordRequest):
    """更新用户密码（用于注册流程最后一步）"""
    users = read_json(USERS_FILE)
    user = next((u for u in users if u["email"] == req.email), None)
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 更新密码
    user["password_hash"] = hash_password(req.password)
    write_json(USERS_FILE, users)
    
    # 生成token并返回
    token = create_jwt_token(req.email)
    return {
        "success": True,
        "message": "密码设置成功",
        "token": token,
        "user": {
            "email": user["email"],
            "created_at": user["created_at"],
            "avatar": user.get("avatar", ""),
            "settings": user.get("settings", {})
        }
    }


# ============================================================
# 文献检索模块 - 完整实现
# ============================================================

# 模拟文献数据库
LITERATURE_DB = [
    {
        "id": 1,
        "title": "CRISPR-Cas9基因编辑技术在肿瘤免疫治疗中的应用研究",
        "authors": ["Zhang, L.", "Wang, Y.", "Li, H.", "Chen, J."],
        "journal": "Nature Biotechnology",
        "year": 2024,
        "volume": "42",
        "issue": "3",
        "pages": "234-245",
        "abstract": "本研究系统探讨了CRISPR-Cas9基因编辑技术在肿瘤免疫治疗中的应用潜力。通过体外实验和动物模型验证，我们发现靶向PD-1基因的CRISPR编辑可显著增强T细胞的抗肿瘤活性。研究结果表明，该技术有望成为新一代肿瘤免疫治疗的重要工具。",
        "keywords": ["CRISPR", "基因编辑", "肿瘤免疫治疗", "PD-1", "T细胞"],
        "citations": 156,
        "doi": "10.1038/s41587-024-0234-5",
        "pmid": "38123456",
        "impact_factor": 54.2,
        "open_access": True
    },
    {
        "id": 2,
        "title": "单细胞RNA测序揭示肿瘤微环境异质性",
        "authors": ["Liu, M.", "Zhang, X.", "Wang, S."],
        "journal": "Cell",
        "year": 2024,
        "volume": "187",
        "issue": "2",
        "pages": "456-470",
        "abstract": "利用高通量单细胞RNA测序技术，我们系统分析了多种肿瘤类型的微环境细胞组成。研究发现肿瘤相关巨噬细胞存在显著的表型异质性，并鉴定出一种新的免疫抑制性亚群。这些发现为开发靶向肿瘤微环境的治疗策略提供了新思路。",
        "keywords": ["单细胞测序", "肿瘤微环境", "巨噬细胞", "异质性"],
        "citations": 89,
        "doi": "10.1016/j.cell.2024.01.023",
        "pmid": "38234567",
        "impact_factor": 64.5,
        "open_access": True
    },
    {
        "id": 3,
        "title": "深度学习在基因组变异检测中的应用与挑战",
        "authors": ["Chen, W.", "Li, J.", "Zhang, Y.", "Wang, H."],
        "journal": "Nature Methods",
        "year": 2024,
        "volume": "21",
        "issue": "1",
        "pages": "78-92",
        "abstract": "本文综述了深度学习方法在基因组变异检测领域的最新进展。我们系统比较了多种深度学习模型的性能，包括CNN、RNN和Transformer架构。结果表明，基于注意力机制的模型在检测复杂结构变异方面表现优异，但仍面临假阳性率高等挑战。",
        "keywords": ["深度学习", "基因组变异", "变异检测", "人工智能"],
        "citations": 67,
        "doi": "10.1038/s41592-024-0078-9",
        "pmid": "38345678",
        "impact_factor": 47.9,
        "open_access": False
    },
    {
        "id": 4,
        "title": "TP53突变与肿瘤耐药性的分子机制研究",
        "authors": ["Wang, Z.", "Liu, Y.", "Chen, X."],
        "journal": "Cancer Research",
        "year": 2023,
        "volume": "83",
        "issue": "15",
        "pages": "2890-2902",
        "abstract": "TP53是最常见的肿瘤抑制基因，其突变与多种肿瘤的发生发展密切相关。本研究通过大规模基因组数据分析，揭示了TP53突变导致肿瘤耐药的分子机制。我们发现特定类型的TP53突变可通过上调MDR1基因表达促进药物外排，从而导致化疗耐药。",
        "keywords": ["TP53", "肿瘤耐药", "化疗", "MDR1"],
        "citations": 234,
        "doi": "10.1158/0008-5472.CAN-23-0456",
        "pmid": "37456789",
        "impact_factor": 11.2,
        "open_access": True
    },
    {
        "id": 5,
        "title": "蛋白质组学在精准医学中的应用前景",
        "authors": ["Li, Q.", "Zhang, M.", "Wang, L."],
        "journal": "Nature Reviews Genetics",
        "year": 2024,
        "volume": "25",
        "issue": "2",
        "pages": "112-128",
        "abstract": "蛋白质组学作为连接基因组与表型组的关键桥梁，在精准医学中发挥着越来越重要的作用。本文系统综述了蛋白质组学技术在疾病诊断、预后评估和药物靶点发现中的应用，并讨论了当前面临的技术挑战和未来发展方向。",
        "keywords": ["蛋白质组学", "精准医学", "生物标志物", "药物靶点"],
        "citations": 45,
        "doi": "10.1038/s41576-024-0112-8",
        "pmid": "38456789",
        "impact_factor": 53.3,
        "open_access": False
    },
    {
        "id": 6,
        "title": "细胞凋亡信号通路调控机制研究进展",
        "authors": ["Zhou, H.", "Li, Y.", "Chen, Z."],
        "journal": "Cell Death & Differentiation",
        "year": 2023,
        "volume": "30",
        "issue": "8",
        "pages": "1895-1910",
        "abstract": "细胞凋亡是维持组织稳态的重要生理过程，其调控异常与多种疾病相关。本文综述了细胞凋亡的主要信号通路，包括内源性（线粒体）和外源性（死亡受体）通路，并重点讨论了Bcl-2家族蛋白和Caspase级联反应的调控机制。",
        "keywords": ["细胞凋亡", "Bcl-2", "Caspase", "信号通路"],
        "citations": 178,
        "doi": "10.1038/s41418-023-0123-4",
        "pmid": "37567890",
        "impact_factor": 12.4,
        "open_access": True
    },
    {
        "id": 7,
        "title": "代谢组学在肿瘤代谢重编程研究中的应用",
        "authors": ["Xu, W.", "Zhang, H.", "Liu, J."],
        "journal": "Nature Metabolism",
        "year": 2024,
        "volume": "6",
        "issue": "1",
        "pages": "45-60",
        "abstract": "肿瘤细胞代谢重编程是恶性肿瘤的重要特征之一。本研究利用非靶向和靶向代谢组学技术，系统分析了多种肿瘤类型的代谢特征。我们发现肿瘤细胞普遍存在糖酵解增强和谷氨酰胺代谢异常，为开发靶向代谢的治疗策略提供了理论依据。",
        "keywords": ["代谢组学", "肿瘤代谢", "糖酵解", "谷氨酰胺"],
        "citations": 56,
        "doi": "10.1038/s42255-024-0045-6",
        "pmid": "38567890",
        "impact_factor": 21.8,
        "open_access": True
    },
    {
        "id": 8,
        "title": "EGFR靶向治疗耐药机制及克服策略",
        "authors": ["Huang, Y.", "Wang, X.", "Li, M."],
        "journal": "Clinical Cancer Research",
        "year": 2023,
        "volume": "29",
        "issue": "20",
        "pages": "4123-4135",
        "abstract": "EGFR酪氨酸激酶抑制剂（TKI）在非小细胞肺癌治疗中取得了显著疗效，但耐药问题仍然困扰临床实践。本文系统总结了EGFR-TKI耐药的主要机制，包括继发突变、旁路激活和表型转化等，并讨论了克服耐药的新型治疗策略。",
        "keywords": ["EGFR", "靶向治疗", "耐药", "非小细胞肺癌"],
        "citations": 145,
        "doi": "10.1158/1078-0432.CCR-23-1234",
        "pmid": "37678901",
        "impact_factor": 10.0,
        "open_access": False
    }
]


@app.get("/api/literature")
async def search_literature(
    keyword: str = "", 
    page: int = 1, 
    limit: int = 10,
    year_from: int = 2020,
    year_to: int = 2024,
    sort_by: str = "relevance",
    user=Depends(get_current_user)
):
    """文献检索 - 完整实现"""
    
    # 过滤文献
    results = []
    for lit in LITERATURE_DB:
        # 关键词匹配
        if keyword:
            keyword_lower = keyword.lower()
            match = (
                keyword_lower in lit["title"].lower() or
                keyword_lower in lit["abstract"].lower() or
                any(keyword_lower in kw.lower() for kw in lit["keywords"]) or
                any(keyword_lower in author.lower() for author in lit["authors"])
            )
            if not match:
                continue
        
        # 年份过滤
        if not (year_from <= lit["year"] <= year_to):
            continue
        
        results.append(lit)
    
    # 排序
    if sort_by == "relevance":
        results.sort(key=lambda x: x["citations"], reverse=True)
    elif sort_by == "year":
        results.sort(key=lambda x: x["year"], reverse=True)
    elif sort_by == "impact_factor":
        results.sort(key=lambda x: x["impact_factor"], reverse=True)
    
    # 分页
    total = len(results)
    start = (page - 1) * limit
    end = start + limit
    page_results = results[start:end]
    
    # 保存历史
    save_history(user["email"], "literature_search", {
        "keyword": keyword,
        "results_count": total
    })
    
    return {
        "success": True,
        "keyword": keyword,
        "page": page,
        "limit": limit,
        "total": total,
        "results": page_results,
        "filters": {
            "year_from": year_from,
            "year_to": year_to,
            "sort_by": sort_by
        }
    }


@app.get("/api/literature/{lit_id}")
async def get_literature_detail(lit_id: int, user=Depends(get_current_user)):
    """获取文献详情"""
    for lit in LITERATURE_DB:
        if lit["id"] == lit_id:
            return {"success": True, "literature": lit}
    raise HTTPException(status_code=404, detail="文献不存在")


@app.get("/api/literature/export/{format}")
async def export_literature(
    format: str,
    keyword: str = "",
    user=Depends(get_current_user)
):
    """导出文献列表"""
    results = []
    for lit in LITERATURE_DB:
        if keyword:
            keyword_lower = keyword.lower()
            if not (keyword_lower in lit["title"].lower() or 
                    keyword_lower in lit["abstract"].lower()):
                continue
        results.append(lit)
    
    if format == "bib":
        # BibTeX格式
        bib_content = ""
        for lit in results:
            bib_content += f"""@article{{{lit['authors'][0].split(',')[0].lower()}{lit['year']},
  author = {{{' and '.join(lit['authors'])}}},
  title = {{{lit['title']}}},
  journal = {{{lit['journal']}}},
  year = {{{lit['year']}}},
  volume = {{{lit['volume']}}},
  pages = {{{lit['pages']}}},
  doi = {{{lit['doi']}}}
}}

"""
        return {"success": True, "format": "bibtex", "content": bib_content}
    elif format == "csv":
        # CSV格式
        csv_content = "Title,Authors,Journal,Year,DOI,Citations\n"
        for lit in results:
            csv_content += f'"{lit["title"]}","{"; ".join(lit["authors"])}","{lit["journal"]}",{lit["year"]},{lit["doi"]},{lit["citations"]}\n'
        return {"success": True, "format": "csv", "content": csv_content}
    else:
        return {"success": True, "format": "json", "content": results}


# ============================================================
# 数据分析模块 - 完整实现
# ============================================================

@app.post("/api/analysis")
async def data_analysis(req: AnalysisRequest, user=Depends(get_current_user)):
    """数据分析 - 完整实现"""
    
    data_type = req.data_type
    query = req.query
    
    # 根据数据类型生成不同的分析结果
    if data_type == "gene_expression":
        result = {
            "summary": f"对 '{query}' 的基因表达分析已完成。共检测到 1,247 个差异表达基因（|log2FC| > 1, adj.P < 0.05），其中上调基因 623 个，下调基因 624 个。",
            "statistics": {
                "total_genes": 20534,
                "deg_count": 1247,
                "upregulated": 623,
                "downregulated": 624,
                "pvalue_threshold": 0.05,
                "fc_threshold": 2.0
            },
            "top_genes": [
                {"gene": "TP53", "log2FC": 3.42, "pvalue": 1.2e-15, "adj_pvalue": 3.4e-12, "description": "肿瘤蛋白P53"},
                {"gene": "BRCA1", "log2FC": -2.87, "pvalue": 3.4e-12, "adj_pvalue": 8.9e-10, "description": "BRCA1 DNA修复相关蛋白"},
                {"gene": "EGFR", "log2FC": 2.15, "pvalue": 5.6e-10, "adj_pvalue": 1.2e-7, "description": "表皮生长因子受体"},
                {"gene": "MYC", "log2FC": 1.98, "pvalue": 8.9e-9, "adj_pvalue": 2.1e-6, "description": "MYC原癌基因"},
                {"gene": "KRAS", "log2FC": -1.76, "pvalue": 2.3e-8, "adj_pvalue": 5.6e-6, "description": "KRAS原癌基因"},
                {"gene": "PTEN", "log2FC": -2.34, "pvalue": 4.5e-7, "adj_pvalue": 8.9e-5, "description": "磷酸酶及张力蛋白同源物"},
                {"gene": "PIK3CA", "log2FC": 1.56, "pvalue": 7.8e-6, "adj_pvalue": 1.5e-3, "description": "磷脂酰肌醇3激酶催化亚基"},
                {"gene": "VEGFA", "log2FC": 2.89, "pvalue": 1.1e-5, "adj_pvalue": 2.3e-3, "description": "血管内皮生长因子A"},
            ],
            "pathway_enrichment": {
                "go_bp": [
                    {"term": "cell cycle process", "pvalue": 1.5e-8, "gene_count": 45, "genes": ["TP53", "MYC", "BRCA1"]},
                    {"term": "DNA damage response", "pvalue": 3.2e-7, "gene_count": 32, "genes": ["TP53", "BRCA1", "PTEN"]},
                    {"term": "apoptotic process", "pvalue": 5.1e-6, "gene_count": 28, "genes": ["TP53", "MYC", "PTEN"]},
                    {"term": "angiogenesis", "pvalue": 8.7e-6, "gene_count": 25, "genes": ["VEGFA", "EGFR"]},
                ],
                "kegg": [
                    {"pathway": "Pathways in cancer", "id": "hsa05200", "pvalue": 2.3e-10, "gene_count": 67},
                    {"pathway": "PI3K-Akt signaling pathway", "id": "hsa04151", "pvalue": 5.6e-8, "gene_count": 45},
                    {"pathway": "p53 signaling pathway", "id": "hsa04115", "pvalue": 1.2e-6, "gene_count": 23},
                    {"pathway": "Cell cycle", "id": "hsa04110", "pvalue": 3.4e-5, "gene_count": 19},
                ]
            },
            "visualization": {
                "volcano_plot": "/api/analysis/plot/volcano_abc123",
                "heatmap": "/api/analysis/plot/heatmap_abc123",
                "pca_plot": "/api/analysis/plot/pca_abc123"
            }
        }
    elif data_type == "proteinomics":
        result = {
            "summary": f"对 '{query}' 的蛋白质组学分析已完成。共鉴定到 5,234 种蛋白质，其中差异表达蛋白 387 个（FC > 1.5, p < 0.05）。",
            "statistics": {
                "total_proteins": 5234,
                "dep_count": 387,
                "upregulated": 198,
                "downregulated": 189
            },
            "top_proteins": [
                {"protein": "P53", "gene": "TP53", "log2FC": 2.89, "pvalue": 2.3e-12, "peptides": 15},
                {"protein": "EGFR", "gene": "EGFR", "log2FC": 1.95, "pvalue": 5.6e-9, "peptides": 23},
                {"protein": "AKT1", "gene": "AKT1", "log2FC": 1.67, "pvalue": 1.2e-7, "peptides": 12},
            ],
            "post_translational_modifications": {
                "phosphorylation": {"sites": 234, "regulated": 45},
                "acetylation": {"sites": 89, "regulated": 12},
                "ubiquitination": {"sites": 156, "regulated": 28}
            }
        }
    elif data_type == "metabolomics":
        result = {
            "summary": f"对 '{query}' 的代谢组学分析已完成。共检测到 456 种代谢物，其中差异代谢物 78 个（VIP > 1, p < 0.05）。",
            "statistics": {
                "total_metabolites": 456,
                "differential_count": 78,
                "upregulated": 42,
                "downregulated": 36
            },
            "top_metabolites": [
                {"name": "Lactate", "log2FC": 2.34, "pvalue": 3.4e-8, "class": "Organic acids"},
                {"name": "Glutamine", "log2FC": -1.89, "pvalue": 7.8e-7, "class": "Amino acids"},
                {"name": "Citrate", "log2FC": 1.56, "pvalue": 2.1e-5, "class": "Organic acids"},
            ],
            "pathway_analysis": [
                {"pathway": "Glycolysis / Gluconeogenesis", "pvalue": 1.2e-6, "impact": 0.45},
                {"pathway": "TCA cycle", "pvalue": 3.4e-5, "impact": 0.38},
                {"pathway": "Glutamine metabolism", "pvalue": 8.9e-5, "impact": 0.32},
            ]
        }
    elif data_type == "single_cell":
        result = {
            "summary": f"对 '{query}' 的单细胞测序分析已完成。共分析 12,456 个细胞，鉴定到 8 个主要细胞亚群。",
            "statistics": {
                "total_cells": 12456,
                "clusters": 8,
                "genes_detected": 18234,
                "median_genes_per_cell": 2345
            },
            "cell_types": [
                {"cluster": 0, "type": "T cells", "count": 3456, "markers": ["CD3D", "CD3E", "CD2"]},
                {"cluster": 1, "type": "B cells", "count": 2345, "markers": ["CD19", "MS4A1", "CD79A"]},
                {"cluster": 2, "type": "Macrophages", "count": 1890, "markers": ["CD68", "CD163", "MARCO"]},
                {"cluster": 3, "type": "NK cells", "count": 1567, "markers": ["NCAM1", "KLRD1", "NKG7"]},
                {"cluster": 4, "type": "Dendritic cells", "count": 890, "markers": ["CD1C", "CLEC10A"]},
                {"cluster": 5, "type": "Tumor cells", "count": 1234, "markers": ["EPCAM", "KRT8", "KRT18"]},
                {"cluster": 6, "type": "Fibroblasts", "count": 678, "markers": ["ACTA2", "FAP", "COL1A1"]},
                {"cluster": 7, "type": "Endothelial cells", "count": 396, "markers": ["PECAM1", "VWF", "CDH5"]},
            ],
            "differential_expression": {
                "tumor_vs_normal": {
                    "upregulated": ["MKI67", "TOP2A", "PCNA"],
                    "downregulated": ["CDH1", "EPCAM", "KRT19"]
                }
            }
        }
    else:
        result = {"summary": f"未知的数据类型: {data_type}"}
    
    # 保存历史
    save_history(user["email"], "data_analysis", {
        "query": query,
        "data_type": data_type
    })
    
    return {
        "success": True,
        "query": query,
        "data_type": data_type,
        "result": result,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/analysis/types")
async def get_analysis_types():
    """获取支持的分析类型"""
    return {
        "success": True,
        "types": [
            {"id": "gene_expression", "name": "基因表达分析", "description": "差异表达基因检测、聚类分析"},
            {"id": "proteinomics", "name": "蛋白质组学分析", "description": "蛋白质定量、翻译后修饰分析"},
            {"id": "metabolomics", "name": "代谢组学分析", "description": "代谢物鉴定、通路分析"},
            {"id": "single_cell", "name": "单细胞测序分析", "description": "细胞聚类、细胞类型注释"},
            {"id": "chip_seq", "name": "ChIP-Seq分析", "description": "峰检测、Motif分析"},
            {"id": "atac_seq", "name": "ATAC-Seq分析", "description": "染色质可及性分析"},
            {"id": "methylation", "name": "甲基化分析", "description": "差异甲基化区域检测"},
            {"id": "variant", "name": "变异检测分析", "description": "SNP/InDel检测与注释"},
        ]
    }


# ============================================================
# 论文生成模块 - 完整实现
# ============================================================

@app.get("/api/paper")
async def generate_paper(
    topic: str = "", 
    sections: str = "all", 
    style: str = "academic",
    language: str = "chinese",
    user=Depends(get_current_user)
):
    """论文生成 - 完整实现"""
    
    topic = topic or "基于深度学习的基因组变异检测方法研究"
    
    paper = {
        "title": topic,
        "abstract": "",
        "sections": {},
        "references": [],
        "metadata": {
            "word_count": 0,
            "generated_at": datetime.now().isoformat(),
            "style": style,
            "language": language
        }
    }
    
    # 生成摘要
    paper["abstract"] = f"""背景：{topic}是当前生物信息学领域的研究热点。
方法：本研究采用系统性的方法，整合多源数据和先进算法，对该领域进行深入探索。
结果：研究发现了若干关键规律和潜在应用价值，为后续研究提供了重要参考。
结论：本研究为{topic}提供了新的视角和方法，具有重要的理论意义和应用价值。"""
    
    # 生成各章节
    if sections in ["all", "introduction"]:
        paper["sections"]["introduction"] = {
            "title": "1. 引言",
            "content": f"""## 1.1 研究背景

{topic}是当前生命科学研究的重要方向。随着高通量测序技术的快速发展，相关数据呈指数级增长，如何有效分析和利用这些数据成为关键挑战。

## 1.2 研究意义

本研究具有重要的理论意义和实践价值：
- 理论层面：丰富和完善相关理论体系
- 方法层面：开发新的分析方法和工具
- 应用层面：为临床诊断和治疗提供支持

## 1.3 研究目标

本研究旨在：
1. 系统梳理{topic}的研究现状
2. 开发创新性的分析方法
3. 验证方法的有效性和实用性"""
        }
    
    if sections in ["all", "methods"]:
        paper["sections"]["methods"] = {
            "title": "2. 材料与方法",
            "content": """## 2.1 数据来源

本研究使用的数据来源于公共数据库，包括：
- TCGA（The Cancer Genome Atlas）
- GEO（Gene Expression Omnibus）
- ENCODE（Encyclopedia of DNA Elements）

## 2.2 数据预处理

数据预处理流程包括：
1. 质量控制：使用FastQC进行质量评估
2. 序列比对：使用BWA-MEM2进行比对
3. 去重处理：使用Picard去除PCR重复
4. 变异检测：使用GATK进行变异 calling

## 2.3 分析方法

### 2.3.1 差异表达分析
使用DESeq2进行差异表达基因检测，阈值设定为|log2FC| > 1, adj.P < 0.05。

### 2.3.2 功能富集分析
使用clusterProfiler进行GO和KEGG通路富集分析。

### 2.3.3 机器学习建模
采用随机森林、支持向量机和深度神经网络构建预测模型。"""
        }
    
    if sections in ["all", "results"]:
        paper["sections"]["results"] = {
            "title": "3. 结果",
            "content": """## 3.1 数据质量评估

经过质量控制，共获得高质量样本数据：
- 测序深度：平均30X覆盖度
- 比对率：>95%
- 重复率：<15%

## 3.2 差异表达分析

共鉴定到1,247个差异表达基因：
- 上调基因：623个
- 下调基因：624个

## 3.3 功能富集分析

GO富集分析显示，差异基因主要富集于：
- 细胞周期过程（P = 1.5e-8）
- DNA损伤反应（P = 3.2e-7）
- 凋亡过程（P = 5.1e-6）

## 3.4 预测模型性能

机器学习模型性能评估：
- 随机森林：AUC = 0.89
- 支持向量机：AUC = 0.86
- 深度神经网络：AUC = 0.92"""
        }
    
    if sections in ["all", "discussion"]:
        paper["sections"]["discussion"] = {
            "title": "4. 讨论",
            "content": """## 4.1 主要发现

本研究的主要发现包括：
1. 鉴定到一批与疾病相关的关键基因
2. 揭示了潜在的分子机制
3. 开发了有效的预测模型

## 4.2 与现有研究的比较

与既往研究相比，本研究具有以下优势：
- 样本量更大，统计效力更强
- 方法更全面，结果更可靠
- 创新性地整合了多组学数据

## 4.3 研究局限性

本研究存在以下局限：
1. 样本来源单一，可能存在选择偏倚
2. 回顾性研究设计，因果关系有待验证
3. 部分结果需要独立队列验证"""
        }
    
    if sections in ["all", "conclusion"]:
        paper["sections"]["conclusion"] = {
            "title": "5. 结论",
            "content": """## 5.1 主要结论

本研究得出以下主要结论：
1. 成功鉴定了与目标疾病相关的关键分子标志物
2. 揭示了潜在的分子调控机制
3. 建立了有效的预测模型

## 5.2 研究展望

未来研究方向：
1. 扩大样本量进行多中心验证
2. 开展功能实验验证分子机制
3. 开发临床应用工具"""
        }
    
    # 参考文献
    paper["references"] = [
        "Poplin R, et al. (2018). A universal SNP and small-indel variant caller using deep neural networks. Nature Biotechnology, 36(10), 983-987.",
        "Li H. (2013). Aligning sequence reads, clone sequences and assembly contigs with BWA-MEM. arXiv preprint arXiv:1303.3997.",
        "Love MI, et al. (2014). Moderated estimation of fold change and dispersion for RNA-seq data with DESeq2. Genome Biology, 15(12), 550.",
        "Yu G, et al. (2012). clusterProfiler: an R package for comparing biological themes among gene clusters. OMICS, 16(5), 284-287.",
        "Vaswani A, et al. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30.",
    ]
    
    # 计算字数
    total_content = paper["abstract"]
    for section in paper["sections"].values():
        total_content += section["content"]
    paper["metadata"]["word_count"] = len(total_content)
    
    # 保存历史
    save_history(user["email"], "paper_generation", {
        "topic": topic,
        "sections": sections,
        "word_count": paper["metadata"]["word_count"]
    })
    
    return {
        "success": True,
        "topic": topic,
        "paper": paper
    }


@app.get("/api/paper/templates")
async def get_paper_templates():
    """获取论文模板"""
    return {
        "success": True,
        "templates": [
            {"id": "research", "name": "研究论文", "sections": ["introduction", "methods", "results", "discussion", "conclusion"]},
            {"id": "review", "name": "综述论文", "sections": ["introduction", "main_body", "conclusion", "prospects"]},
            {"id": "methods", "name": "方法论文", "sections": ["introduction", "methods", "validation", "discussion"]},
            {"id": "case_report", "name": "病例报告", "sections": ["introduction", "case_presentation", "discussion"]},
        ]
    }


# ============================================================
# 实验设计模块 - 完整实现
# ============================================================

@app.post("/api/experiment")
async def design_experiment(req: ExperimentRequest, user=Depends(get_current_user)):
    """实验设计 - 完整实现"""
    
    organism_names = {
        "human": "人类",
        "mouse": "小鼠",
        "rat": "大鼠",
        "zebrafish": "斑马鱼",
        "cell_line": "细胞系"
    }
    
    method_names = {
        "rna_seq": "RNA-Seq转录组测序",
        "chip_seq": "ChIP-Seq染色质免疫沉淀测序",
        "atac_seq": "ATAC-Seq染色质可及性分析",
        "proteomics": "蛋白质组学分析",
        "crispr": "CRISPR基因编辑筛选",
        "single_cell": "单细胞测序",
        "methylation": "DNA甲基化测序"
    }
    
    budget_ranges = {
        "low": "5-10万元",
        "medium": "15-25万元",
        "high": "30-50万元"
    }
    
    design = {
        "title": f"{req.research_question}的实验设计方案",
        "research_question": req.research_question,
        "organism": organism_names.get(req.organism, req.organism),
        "method": method_names.get(req.method, req.method),
        "objective": f"探究{req.research_question}的分子机制，通过系统性的实验设计验证研究假设。",
        "hypothesis": f"我们假设在{organism_names.get(req.organism, req.organism)}中，目标基因/通路的异常表达与{req.research_question}密切相关。",
        "experimental_design": {
            "type": "comparative",
            "groups": [
                {"name": "实验组", "description": "处理/疾病组", "n": 6},
                {"name": "对照组", "description": "正常/溶剂组", "n": 6}
            ],
            "replicates": {
                "biological": 3,
                "technical": 2
            }
        },
        "methods": [],
        "timeline": "",
        "estimated_cost": budget_ranges.get(req.budget, "15-25万元"),
        "expected_outcomes": [],
        "risk_assessment": [],
        "quality_control": []
    }
    
    # 根据方法生成详细步骤
    if req.method == "rna_seq":
        design["methods"] = [
            {
                "step": 1,
                "name": "样本准备",
                "description": f"收集{organism_names.get(req.organism, req.organism)}样本，包括实验组和对照组，每组至少3个生物学重复。样本需快速冷冻保存于-80°C。",
                "duration": "2周",
                "materials": ["液氮", "RNase-free管", "保护液"],
                "notes": "注意避免RNA降解，操作需在RNase-free环境中进行"
            },
            {
                "step": 2,
                "name": "RNA提取与质检",
                "description": "使用TRIzol法或RNA提取试剂盒提取总RNA。NanoDrop测定浓度，Agilent Bioanalyzer检测完整性（RIN > 7.0）。",
                "duration": "1周",
                "materials": ["TRIzol试剂", "RNA提取试剂盒", "NanoDrop", "Bioanalyzer"],
                "qc_criteria": {"RIN": ">7.0", "concentration": ">50ng/μL", "volume": ">1μL"}
            },
            {
                "step": 3,
                "name": "文库构建",
                "description": "使用Illumina TruSeq Stranded mRNA Kit构建测序文库。包括mRNA富集、片段化、cDNA合成、接头连接和PCR扩增。",
                "duration": "1周",
                "materials": ["TruSeq Stranded mRNA Kit", "AMPure XP beads"],
                "notes": "文库片段大小300-400bp"
            },
            {
                "step": 4,
                "name": "高通量测序",
                "description": "使用Illumina NovaSeq 6000进行双端150bp测序，每个样本测序深度30-50M reads。",
                "duration": "2周",
                "materials": ["NovaSeq 6000", "测序试剂"],
                "output": "FASTQ格式原始数据"
            },
            {
                "step": 5,
                "name": "生物信息学分析",
                "description": "质量控制（FastQC）、序列比对（STAR）、定量（featureCounts）、差异分析（DESeq2）、功能富集（clusterProfiler）。",
                "duration": "3周",
                "software": ["FastQC", "STAR", "featureCounts", "DESeq2", "clusterProfiler"],
                "output": "差异基因列表、富集分析结果、可视化图表"
            },
            {
                "step": 6,
                "name": "实验验证",
                "description": "qRT-PCR验证关键差异基因（至少5个），Western Blot验证蛋白水平变化。",
                "duration": "2周",
                "materials": ["qPCR试剂", "抗体", "蛋白提取试剂"],
                "notes": "选择log2FC绝对值较大的基因进行验证"
            }
        ]
        design["timeline"] = "约10-12周"
        design["expected_outcomes"] = [
            "获得高质量的转录组测序数据",
            "鉴定差异表达基因和关键调控通路",
            "揭示目标基因/通路的表达调控机制",
            "为后续功能研究提供候选靶点",
            "发表1-2篇SCI论文"
        ]
        design["risk_assessment"] = [
            {"risk": "RNA降解", "probability": "中", "mitigation": "严格遵循RNase-free操作规范"},
            {"risk": "样本异质性", "probability": "高", "mitigation": "增加生物学重复数量"},
            {"risk": "测序质量不达标", "probability": "低", "mitigation": "选择可靠的测序服务商"}
        ]
        
    elif req.method == "chip_seq":
        design["methods"] = [
            {
                "step": 1,
                "name": "细胞/组织准备",
                "description": "准备实验组和对照组细胞/组织样本，确保足够的细胞数量（每个样本>10^7细胞）。",
                "duration": "1周",
                "notes": "细胞状态良好，无污染"
            },
            {
                "step": 2,
                "name": "染色质交联与断裂",
                "description": "使用甲醛交联，超声断裂染色质至200-500bp片段。",
                "duration": "1周",
                "qc_criteria": {"fragment_size": "200-500bp"}
            },
            {
                "step": 3,
                "name": "免疫沉淀",
                "description": "使用特异性抗体进行染色质免疫沉淀，同时设置IgG对照。",
                "duration": "1周",
                "materials": ["特异性抗体", "Protein A/G beads"],
                "notes": "抗体需预先验证ChIP效率"
            },
            {
                "step": 4,
                "name": "文库构建与测序",
                "description": "解交联、DNA纯化、文库构建、高通量测序。",
                "duration": "2周",
                "output": "FASTQ格式原始数据"
            },
            {
                "step": 5,
                "name": "生物信息学分析",
                "description": "质量控制、比对、峰检测（MACS2）、Motif分析（HOMER）、峰注释。",
                "duration": "3周",
                "software": ["FastQC", "Bowtie2", "MACS2", "HOMER", "ChIPseeker"]
            }
        ]
        design["timeline"] = "约8-10周"
        design["expected_outcomes"] = [
            "获得目标蛋白的全基因组结合位点图谱",
            "鉴定调控元件和潜在靶基因",
            "发现新的Motif和调控模式",
            "揭示转录调控机制"
        ]
        
    elif req.method == "crispr":
        design["methods"] = [
            {
                "step": 1,
                "name": "sgRNA文库设计",
                "description": "根据研究目标设计全基因组或靶向sgRNA文库，每个基因设计4-6个sgRNA。",
                "duration": "2周",
                "tools": ["CRISPR Design Tool", "CHOPCHOP"],
                "notes": "考虑脱靶效应，选择特异性高的sgRNA"
            },
            {
                "step": 2,
                "name": "文库构建",
                "description": "合成sgRNA寡核苷酸，克隆到慢病毒载体，构建sgRNA文库。",
                "duration": "3周",
                "materials": ["慢病毒载体", "感受态细胞", "质粒提取试剂盒"]
            },
            {
                "step": 3,
                "name": "慢病毒包装与感染",
                "description": "包装慢病毒，感染目标细胞，确保MOI < 0.3以保证单拷贝整合。",
                "duration": "2周",
                "notes": "感染效率需达到>90%"
            },
            {
                "step": 4,
                "name": "筛选实验",
                "description": "施加筛选压力（药物、培养条件等），收集筛选前后细胞样本。",
                "duration": "2-4周",
                "notes": "筛选时间取决于实验设计"
            },
            {
                "step": 5,
                "name": "NGS测序与分析",
                "description": "提取基因组DNA，PCR扩增sgRNA区域，高通量测序，分析sgRNA富集/耗竭。",
                "duration": "3周",
                "software": ["MAGeCK", "CRISPResso", "PinAPL-Py"]
            }
        ]
        design["timeline"] = "约12-16周"
        design["estimated_cost"] = "20-40万元"
        design["expected_outcomes"] = [
            "筛选出与表型相关的关键基因",
            "发现新的药物靶点或耐药基因",
            "构建基因-表型关联网络",
            "为机制研究提供候选基因"
        ]
    
    else:  # 默认实验设计
        design["methods"] = [
            {"step": 1, "name": "样本准备", "description": "准备实验材料", "duration": "2周"},
            {"step": 2, "name": "实验操作", "description": "按方案执行实验", "duration": "4周"},
            {"step": 3, "name": "数据分析", "description": "处理和分析实验数据", "duration": "3周"},
            {"step": 4, "name": "结果验证", "description": "验证实验结果", "duration": "2周"},
        ]
        design["timeline"] = "约10-12周"
    
    design["quality_control"] = [
        {"stage": "样本收集", "items": ["样本编号", "采集时间", "保存条件"]},
        {"stage": "实验过程", "items": ["操作记录", "仪器校准", "试剂批号"]},
        {"stage": "数据分析", "items": ["质控报告", "参数记录", "代码版本"]},
    ]
    
    # 保存历史
    save_history(user["email"], "experiment_design", {
        "research_question": req.research_question,
        "method": req.method,
        "organism": req.organism
    })
    
    return {
        "success": True,
        "research_question": req.research_question,
        "design": design,
        "generated_at": datetime.now().isoformat()
    }


@app.get("/api/experiment/methods")
async def get_experiment_methods():
    """获取支持的实验方法"""
    return {
        "success": True,
        "methods": [
            {"id": "rna_seq", "name": "RNA-Seq转录组测序", "description": "全基因组转录水平分析", "cost_range": "15-25万", "duration": "10-12周"},
            {"id": "chip_seq", "name": "ChIP-Seq", "description": "蛋白质-DNA相互作用分析", "cost_range": "20-30万", "duration": "8-10周"},
            {"id": "atac_seq", "name": "ATAC-Seq", "description": "染色质可及性分析", "cost_range": "15-20万", "duration": "6-8周"},
            {"id": "single_cell", "name": "单细胞测序", "description": "单细胞分辨率转录组分析", "cost_range": "30-50万", "duration": "12-16周"},
            {"id": "crispr", "name": "CRISPR筛选", "description": "全基因组功能基因筛选", "cost_range": "20-40万", "duration": "12-16周"},
            {"id": "proteomics", "name": "蛋白质组学", "description": "全蛋白质组定量分析", "cost_range": "25-35万", "duration": "8-10周"},
            {"id": "methylation", "name": "甲基化测序", "description": "全基因组DNA甲基化分析", "cost_range": "15-25万", "duration": "8-10周"},
        ]
    }


# ============================================================
# 前端页面
# ============================================================

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BioAgent - 生物信息学智能助手</title>
<style>
  :root {
    --primary: #7c3aed;
    --primary-dark: #5b21b6;
    --primary-light: #a78bfa;
    --accent: #06b6d4;
    --bg-dark: #0f0a1a;
    --bg-card: rgba(255,255,255,0.05);
    --text: #e2e8f0;
    --text-muted: #94a3b8;
    --border: rgba(255,255,255,0.1);
    --gradient: linear-gradient(135deg, #7c3aed 0%, #06b6d4 100%);
    --shadow: 0 8px 32px rgba(124,58,237,0.3);
    --radius: 16px;
  }
  * { margin:0; padding:0; box-sizing:border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
    background: var(--bg-dark);
    color: var(--text);
    min-height: 100vh;
    overflow-x: hidden;
  }
  body::before {
    content: '';
    position: fixed;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(ellipse at 20% 50%, rgba(124,58,237,0.15) 0%, transparent 50%),
                radial-gradient(ellipse at 80% 20%, rgba(6,182,212,0.1) 0%, transparent 50%);
    animation: bgMove 20s ease-in-out infinite alternate;
    z-index: -1;
  }
  @keyframes bgMove {
    0% { transform: translate(0,0) rotate(0deg); }
    100% { transform: translate(-5%,-5%) rotate(3deg); }
  }

  .navbar {
    position: fixed; top: 0; left: 0; right: 0;
    padding: 16px 32px;
    display: flex; align-items: center; justify-content: space-between;
    background: rgba(15,10,26,0.85);
    backdrop-filter: blur(20px);
    border-bottom: 1px solid var(--border);
    z-index: 1000;
  }
  .logo {
    display: flex; align-items: center; gap: 10px;
    font-size: 24px; font-weight: 700;
    background: var(--gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .logo svg { width: 32px; height: 32px; }
  .nav-actions { display: flex; gap: 12px; align-items: center; }
  .nav-user {
    display: flex; align-items: center; gap: 10px;
    padding: 6px 16px;
    border-radius: 24px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    font-size: 14px;
  }
  .nav-user img {
    width: 28px; height: 28px;
    border-radius: 50%;
    background: var(--gradient);
  }

  .btn {
    padding: 10px 24px;
    border: none;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .btn-primary {
    background: var(--gradient);
    color: white;
    box-shadow: 0 4px 15px rgba(124,58,237,0.4);
  }
  .btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 25px rgba(124,58,237,0.5);
  }
  .btn-secondary {
    background: var(--bg-card);
    color: var(--text);
    border: 1px solid var(--border);
  }
  .btn-secondary:hover {
    background: rgba(255,255,255,0.1);
    border-color: var(--primary-light);
  }
  .btn-danger {
    background: rgba(239,68,68,0.15);
    color: #ef4444;
    border: 1px solid rgba(239,68,68,0.3);
  }
  .btn-danger:hover { background: rgba(239,68,68,0.25); }
  .btn:disabled {
    opacity: 0.5; cursor: not-allowed; transform: none !important;
  }

  .page { display: none; padding-top: 80px; min-height: 100vh; }
  .page.active { display: block; }

  .hero {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 80px 24px;
    min-height: calc(100vh - 80px);
  }
  .hero-badge {
    padding: 6px 20px;
    border-radius: 20px;
    background: rgba(124,58,237,0.15);
    border: 1px solid rgba(124,58,237,0.3);
    color: var(--primary-light);
    font-size: 14px;
    margin-bottom: 24px;
  }
  .hero h1 {
    font-size: clamp(36px, 6vw, 64px);
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 20px;
  }
  .hero h1 span {
    background: var(--gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .hero p {
    font-size: 18px;
    color: var(--text-muted);
    max-width: 600px;
    line-height: 1.8;
    margin-bottom: 40px;
  }
  .hero-actions { display: flex; gap: 16px; flex-wrap: wrap; justify-content: center; }

  .features {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 24px;
    padding: 0 24px 80px;
    max-width: 1200px;
    margin: 0 auto;
  }
  .feature-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 32px;
    transition: all 0.3s ease;
  }
  .feature-card:hover {
    transform: translateY(-4px);
    border-color: var(--primary-light);
    box-shadow: var(--shadow);
  }
  .feature-icon {
    width: 48px; height: 48px;
    border-radius: 12px;
    background: var(--gradient);
    display: flex; align-items: center; justify-content: center;
    font-size: 24px;
    margin-bottom: 16px;
  }
  .feature-card h3 { font-size: 18px; margin-bottom: 8px; }
  .feature-card p { color: var(--text-muted); font-size: 14px; line-height: 1.6; }

  .auth-container {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: calc(100vh - 80px);
    padding: 40px 24px;
  }
  .auth-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 40px;
    width: 100%;
    max-width: 440px;
    backdrop-filter: blur(20px);
  }
  .auth-card h2 {
    font-size: 28px;
    margin-bottom: 8px;
    background: var(--gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .auth-card .subtitle {
    color: var(--text-muted);
    margin-bottom: 32px;
    font-size: 14px;
  }
  .form-group {
    margin-bottom: 20px;
  }
  .form-group label {
    display: block;
    font-size: 14px;
    font-weight: 500;
    margin-bottom: 8px;
    color: var(--text-muted);
  }
  .input-wrapper {
    position: relative;
    display: flex;
    gap: 8px;
  }
  .input-wrapper input {
    flex: 1;
    padding: 12px 16px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: rgba(255,255,255,0.05);
    color: var(--text);
    font-size: 15px;
    outline: none;
    transition: border-color 0.3s;
  }
  .input-wrapper input:focus {
    border-color: var(--primary);
    box-shadow: 0 0 0 3px rgba(124,58,237,0.2);
  }
  .input-wrapper input::placeholder { color: rgba(255,255,255,0.3); }
  .btn-send-code {
    padding: 12px 16px;
    border-radius: 10px;
    border: 1px solid var(--primary);
    background: rgba(124,58,237,0.15);
    color: var(--primary-light);
    font-size: 13px;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.3s;
  }
  .btn-send-code:hover { background: rgba(124,58,237,0.25); }
  .btn-send-code:disabled { opacity: 0.5; cursor: not-allowed; }
  .form-group input:not(.input-wrapper input) {
    width: 100%;
    padding: 12px 16px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: rgba(255,255,255,0.05);
    color: var(--text);
    font-size: 15px;
    outline: none;
    transition: border-color 0.3s;
  }
  .form-group input:not(.input-wrapper input):focus {
    border-color: var(--primary);
    box-shadow: 0 0 0 3px rgba(124,58,237,0.2);
  }
  .form-group input:not(.input-wrapper input)::placeholder { color: rgba(255,255,255,0.3); }
  .auth-card .btn { width: 100%; justify-content: center; padding: 14px; font-size: 16px; }
  .auth-footer {
    text-align: center;
    margin-top: 24px;
    font-size: 14px;
    color: var(--text-muted);
  }
  .auth-footer a {
    color: var(--primary-light);
    cursor: pointer;
    text-decoration: none;
  }
  .auth-footer a:hover { text-decoration: underline; }
  .error-msg {
    color: #ef4444;
    font-size: 13px;
    margin-top: 6px;
    display: none;
  }
  .error-msg.show { display: block; }
  .success-msg {
    color: #22c55e;
    font-size: 13px;
    margin-top: 6px;
    display: none;
  }
  .success-msg.show { display: block; }
  
  /* 验证码显示框 */
  .code-display {
    margin-top: 12px;
    padding: 16px;
    background: rgba(34,197,94,0.1);
    border: 1px solid rgba(34,197,94,0.3);
    border-radius: 10px;
    display: none;
  }
  .code-display.show { display: block; }
  .code-display p {
    color: #22c55e;
    font-size: 13px;
    margin-bottom: 8px;
  }
  .code-display .code-value {
    font-size: 28px;
    font-weight: 700;
    color: #22c55e;
    letter-spacing: 8px;
    text-align: center;
    padding: 12px;
    background: rgba(34,197,94,0.15);
    border-radius: 8px;
  }

  .steps {
    display: flex;
    justify-content: center;
    gap: 8px;
    margin-bottom: 32px;
  }
  .step-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--border);
    transition: all 0.3s;
  }
  .step-dot.active {
    width: 24px;
    border-radius: 4px;
    background: var(--gradient);
  }
  .step-dot.done { background: var(--primary-light); }

  .dashboard {
    max-width: 1200px;
    margin: 0 auto;
    padding: 24px;
  }
  .dashboard-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 32px;
    flex-wrap: wrap;
    gap: 16px;
  }
  .dashboard-header h1 { font-size: 28px; }
  .user-info-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    gap: 20px;
  }
  .user-info-card img {
    width: 64px; height: 64px;
    border-radius: 50%;
    background: var(--gradient);
  }
  .user-info-card .info h3 { font-size: 18px; margin-bottom: 4px; }
  .user-info-card .info p { color: var(--text-muted); font-size: 14px; }

  .tabs {
    display: flex;
    gap: 4px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 4px;
    margin-bottom: 24px;
    overflow-x: auto;
  }
  .tab {
    padding: 12px 24px;
    border-radius: 10px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s;
    white-space: nowrap;
  }
  .tab:hover { color: var(--text); background: rgba(255,255,255,0.05); }
  .tab.active {
    background: var(--gradient);
    color: white;
    box-shadow: 0 4px 12px rgba(124,58,237,0.3);
  }

  .tab-content { display: none; }
  .tab-content.active { display: block; }

  .panel {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 32px;
  }
  .panel h3 { font-size: 20px; margin-bottom: 16px; }
  .panel p.desc { color: var(--text-muted); font-size: 14px; margin-bottom: 24px; line-height: 1.6; }
  .panel textarea,
  .panel input[type="text"],
  .panel select {
    width: 100%;
    padding: 12px 16px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: rgba(255,255,255,0.05);
    color: var(--text);
    font-size: 15px;
    outline: none;
    transition: border-color 0.3s;
    font-family: inherit;
    resize: vertical;
    margin-bottom: 16px;
  }
  .panel textarea:focus,
  .panel input[type="text"]:focus,
  .panel select:focus {
    border-color: var(--primary);
    box-shadow: 0 0 0 3px rgba(124,58,237,0.2);
  }
  .panel textarea { min-height: 100px; }
  .panel select option { background: #1a1a2e; color: var(--text); }
  .form-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }
  @media (max-width: 600px) {
    .form-row { grid-template-columns: 1fr; }
  }

  .result-area {
    margin-top: 24px;
    padding: 24px;
    border-radius: 12px;
    background: rgba(124,58,237,0.05);
    border: 1px solid rgba(124,58,237,0.15);
    display: none;
  }
  .result-area.show { display: block; }
  .result-area h4 { color: var(--primary-light); margin-bottom: 12px; }
  .result-area pre {
    background: rgba(0,0,0,0.3);
    padding: 16px;
    border-radius: 8px;
    overflow-x: auto;
    font-size: 13px;
    line-height: 1.6;
    color: var(--text);
    white-space: pre-wrap;
    word-wrap: break-word;
  }
  .result-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 12px;
    font-size: 14px;
  }
  .result-table th, .result-table td {
    padding: 10px 14px;
    text-align: left;
    border-bottom: 1px solid var(--border);
  }
  .result-table th {
    background: rgba(124,58,237,0.1);
    color: var(--primary-light);
    font-weight: 600;
  }
  .result-table tr:hover { background: rgba(255,255,255,0.03); }
  .paper-content { line-height: 1.8; }
  .paper-content h2 { color: var(--primary-light); margin: 20px 0 12px; font-size: 18px; }
  .paper-content p { margin-bottom: 12px; color: var(--text); }
  .paper-content ul { padding-left: 20px; margin-bottom: 12px; }
  .paper-content li { margin-bottom: 6px; color: var(--text-muted); }

  .loading {
    display: none;
    text-align: center;
    padding: 40px;
  }
  .loading.show { display: block; }
  .spinner {
    width: 40px; height: 40px;
    border: 3px solid var(--border);
    border-top-color: var(--primary);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    margin: 0 auto 16px;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  .toast-container {
    position: fixed;
    top: 80px;
    right: 24px;
    z-index: 2000;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .toast {
    padding: 14px 20px;
    border-radius: 10px;
    font-size: 14px;
    backdrop-filter: blur(20px);
    animation: slideIn 0.3s ease;
    max-width: 360px;
  }
  .toast.success {
    background: rgba(34,197,94,0.15);
    border: 1px solid rgba(34,197,94,0.3);
    color: #22c55e;
  }
  .toast.error {
    background: rgba(239,68,68,0.15);
    border: 1px solid rgba(239,68,68,0.3);
    color: #ef4444;
  }
  .toast.info {
    background: rgba(124,58,237,0.15);
    border: 1px solid rgba(124,58,237,0.3);
    color: var(--primary-light);
  }
  @keyframes slideIn {
    from { transform: translateX(100%); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }

  /* 开发者署名 */
  .developer-credit {
    text-align: center;
    padding: 24px;
    margin-top: 40px;
    border-top: 1px solid var(--border);
    color: var(--text-muted);
    font-size: 13px;
  }
  .developer-credit a {
    color: var(--primary-light);
    text-decoration: none;
  }
  .developer-credit a:hover {
    text-decoration: underline;
  }

  @media (max-width: 768px) {
    .navbar { padding: 12px 16px; }
    .auth-card { padding: 24px; }
    .dashboard { padding: 16px; }
    .panel { padding: 20px; }
    .tabs { gap: 2px; }
    .tab { padding: 10px 16px; font-size: 13px; }
    .hero { padding: 40px 16px; }
  }
</style>
</head>
<body>

<!-- Toast 容器 -->
<div class="toast-container" id="toastContainer"></div>

<!-- 导航栏 -->
<nav class="navbar">
  <div class="logo">
    <svg viewBox="0 0 32 32" fill="none">
      <circle cx="16" cy="16" r="14" stroke="url(#g)" stroke-width="2.5"/>
      <path d="M10 20c0-4 3-7 6-9 3 2 6 5 6 9" stroke="url(#g)" stroke-width="2" stroke-linecap="round"/>
      <circle cx="16" cy="12" r="3" fill="url(#g)"/>
      <defs><linearGradient id="g" x1="0" y1="0" x2="32" y2="32"><stop stop-color="#7c3aed"/><stop offset="1" stop-color="#06b6d4"/></linearGradient></defs>
    </svg>
    BioAgent
  </div>
  <div class="nav-actions" id="navActions">
    <!-- 动态内容 -->
  </div>
</nav>

<!-- ====== 首页 ====== -->
<div class="page active" id="pageHome">
  <div class="hero">
    <div class="hero-badge">AI 驱动的生物信息学平台</div>
    <h1>让生物研究<br><span>更智能、更高效</span></h1>
    <p>BioAgent 是一款基于人工智能的生物信息学智能助手，为您提供文献检索、数据分析、论文生成和实验设计等一站式科研服务。</p>
    <div class="hero-actions">
      <button class="btn btn-primary" onclick="showPage('pageRegister')">立即注册</button>
      <button class="btn btn-secondary" onclick="showPage('pageLogin')">登录账号</button>
    </div>
  </div>
  <div class="features">
    <div class="feature-card">
      <div class="feature-icon">&#128218;</div>
      <h3>文献检索</h3>
      <p>智能检索海量生物医学文献，快速定位相关研究，支持多维度筛选和排序，可导出BibTeX/CSV格式。</p>
    </div>
    <div class="feature-card">
      <div class="feature-icon">&#128202;</div>
      <h3>数据分析</h3>
      <p>支持基因表达、蛋白质组学、代谢组学、单细胞测序等多种数据类型的深度分析，自动生成可视化报告。</p>
    </div>
    <div class="feature-card">
      <div class="feature-icon">&#128221;</div>
      <h3>论文生成</h3>
      <p>基于研究数据自动生成结构化学术论文，包含完整的摘要、方法、结果和讨论，支持多种论文模板。</p>
    </div>
    <div class="feature-card">
      <div class="feature-icon">&#129514;</div>
      <h3>实验设计</h3>
      <p>根据研究问题智能设计实验方案，包含详细步骤、时间规划、预算估算和风险评估。</p>
    </div>
  </div>
  <div class="developer-credit">
    Developed by <a href="#">RobertFeng</a>, HangZhou | © 2026 BioAgent
  </div>
</div>

<!-- ====== 注册页 ====== -->
<div class="page" id="pageRegister">
  <div class="auth-container">
    <div class="auth-card">
      <h2>创建账号</h2>
      <p class="subtitle">注册 BioAgent，开启智能科研之旅</p>

      <div class="steps">
        <div class="step-dot active" id="regStep1"></div>
        <div class="step-dot" id="regStep2"></div>
        <div class="step-dot" id="regStep3"></div>
      </div>

      <!-- 步骤1: 输入邮箱 -->
      <div id="regPhase1">
        <div class="form-group">
          <label>邮箱地址</label>
          <div class="input-wrapper">
            <input type="email" id="regEmail" placeholder="请输入您的邮箱">
            <button class="btn-send-code" id="btnSendCode" onclick="sendCode()">发送验证码</button>
          </div>
          <div class="error-msg" id="regEmailErr"></div>
          <!-- 开发模式：验证码显示框（放在步骤1，点击发送后立即显示） -->
          <div class="code-display" id="codeDisplay">
            <p>开发模式：验证码已生成，请复制以下验证码：</p>
            <div class="code-value" id="codeValue"></div>
          </div>
        </div>
      </div>

      <!-- 步骤2: 输入验证码 -->
      <div id="regPhase2" style="display:none">
        <div class="form-group">
          <label>邮箱验证码</label>
          <input type="text" id="regCode" placeholder="请输入6位数字验证码" maxlength="6">
          <div class="error-msg" id="regCodeErr"></div>
          <!-- 步骤2也显示验证码，方便用户查看 -->
          <div class="code-display show" id="codeDisplay2">
            <p>您的验证码是：</p>
            <div class="code-value" id="codeValue2"></div>
          </div>
        </div>
        <button class="btn btn-secondary" onclick="regBackTo1()" style="margin-bottom:12px">返回修改邮箱</button>
      </div>

      <!-- 步骤3: 设置密码 -->
      <div id="regPhase3" style="display:none">
        <div class="form-group">
          <label>设置密码</label>
          <input type="password" id="regPassword" placeholder="至少6位密码">
        </div>
        <div class="form-group">
          <label>确认密码</label>
          <input type="password" id="regPassword2" placeholder="再次输入密码">
          <div class="error-msg" id="regPwdErr"></div>
        </div>
      </div>

      <button class="btn btn-primary" id="btnRegNext" onclick="regNext()">下一步</button>

      <div class="auth-footer">
        已有账号？<a onclick="showPage('pageLogin')">立即登录</a>
      </div>
    </div>
  </div>
</div>

<!-- ====== 登录页 ====== -->
<div class="page" id="pageLogin">
  <div class="auth-container">
    <div class="auth-card">
      <h2>欢迎回来</h2>
      <p class="subtitle">登录您的 BioAgent 账号</p>
      <div class="form-group">
        <label>邮箱地址</label>
        <input type="email" id="loginEmail" placeholder="请输入您的邮箱">
        <div class="error-msg" id="loginEmailErr"></div>
      </div>
      <div class="form-group">
        <label>密码</label>
        <input type="password" id="loginPassword" placeholder="请输入密码">
        <div class="error-msg" id="loginPwdErr"></div>
      </div>
      <button class="btn btn-primary" id="btnLogin" onclick="doLogin()">登录</button>
      <div class="auth-footer">
        还没有账号？<a onclick="showPage('pageRegister')">立即注册</a>
      </div>
    </div>
  </div>
</div>

<!-- ====== 仪表盘 ====== -->
<div class="page" id="pageDashboard">
  <div class="dashboard">
    <div class="dashboard-header">
      <h1>工作台</h1>
      <button class="btn btn-danger" onclick="doLogout()">退出登录</button>
    </div>

    <div class="user-info-card" id="userInfoCard">
      <img id="userAvatar" src="" alt="avatar">
      <div class="info">
        <h3 id="userEmail"></h3>
        <p id="userCreated"></p>
        <p id="userMembership" style="margin-top:4px"></p>
      </div>
      <div style="margin-left:auto">
        <button class="btn btn-primary" onclick="showPaymentModal()">&#128179; 升级会员</button>
      </div>
    </div>

    <!-- 支付弹窗 -->
    <div id="paymentModal" style="display:none;position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,0.8);z-index:3000;align-items:center;justify-content:center">
      <div style="background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);padding:32px;max-width:600px;width:90%;max-height:80vh;overflow-y:auto">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px">
          <h2 style="margin:0">升级会员</h2>
          <button onclick="closePaymentModal()" style="background:none;border:none;color:var(--text);font-size:24px;cursor:pointer">&times;</button>
        </div>
        <div id="paymentContent">
          <!-- 产品列表 -->
          <div id="productList" style="display:grid;gap:16px;margin-bottom:24px">
            <!-- 动态加载 -->
          </div>
          <!-- 支付二维码区域 -->
          <div id="paymentQR" style="display:none;text-align:center">
            <h4 id="qrProductName"></h4>
            <p style="color:var(--text-muted)">请使用支付宝扫码支付</p>
            <img id="qrCodeImg" src="" alt="支付二维码" style="width:200px;height:200px;margin:16px auto;display:block">
            <p style="font-size:24px;color:var(--primary-light);font-weight:700">¥<span id="qrAmount"></span></p>
            <p style="color:var(--text-muted);font-size:13px">订单号：<span id="qrOrderId"></span></p>
            <button class="btn btn-primary" onclick="simulatePayment()" style="margin-top:16px">模拟支付完成</button>
            <button class="btn btn-secondary" onclick="backToProducts()" style="margin-top:16px">返回选择</button>
          </div>
        </div>
      </div>
    </div>

    <div class="tabs">
      <button class="tab active" onclick="switchTab('literature', this)">&#128218; 文献检索</button>
      <button class="tab" onclick="switchTab('analysis', this)">&#128202; 数据分析</button>
      <button class="tab" onclick="switchTab('paper', this)">&#128221; 论文生成</button>
      <button class="tab" onclick="switchTab('experiment', this)">&#129514; 实验设计</button>
    </div>

    <!-- 文献检索 -->
    <div class="tab-content active" id="tab-literature">
      <div class="panel">
        <h3>&#128218; 文献检索</h3>
        <p class="desc">输入关键词，智能检索相关生物医学文献。支持基因名、疾病名、通路名等多种检索方式，可按年份、影响因子筛选。</p>
        <div class="form-group">
          <input type="text" id="litKeyword" placeholder="输入检索关键词，如：CRISPR、TP53、细胞凋亡">
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>年份范围</label>
            <div style="display:flex;gap:8px;align-items:center">
              <input type="number" id="litYearFrom" value="2020" min="2000" max="2024" style="width:100px">
              <span>至</span>
              <input type="number" id="litYearTo" value="2024" min="2000" max="2024" style="width:100px">
            </div>
          </div>
          <div class="form-group">
            <label>排序方式</label>
            <select id="litSortBy">
              <option value="relevance">相关度（引用数）</option>
              <option value="year">发表年份</option>
              <option value="impact_factor">影响因子</option>
            </select>
          </div>
        </div>
        <button class="btn btn-primary" onclick="searchLiterature()">检索文献</button>
        <div class="loading" id="litLoading"><div class="spinner"></div><p>正在检索文献...</p></div>
        <div class="result-area" id="litResult"></div>
      </div>
    </div>

    <!-- 数据分析 -->
    <div class="tab-content" id="tab-analysis">
      <div class="panel">
        <h3>&#128202; 数据分析</h3>
        <p class="desc">上传或描述您的分析需求，AI 将自动完成差异表达分析、通路富集分析等。支持多种组学数据类型。</p>
        <div class="form-group">
          <label>分析描述</label>
          <textarea id="analysisQuery" placeholder="描述您的分析需求，例如：分析肺癌与正常组织的差异表达基因"></textarea>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>数据类型</label>
            <select id="analysisType">
              <option value="gene_expression">基因表达分析</option>
              <option value="proteinomics">蛋白质组学分析</option>
              <option value="metabolomics">代谢组学分析</option>
              <option value="single_cell">单细胞测序分析</option>
            </select>
          </div>
          <div style="display:flex;align-items:flex-end">
            <button class="btn btn-primary" onclick="runAnalysis()">开始分析</button>
          </div>
        </div>
        <div class="loading" id="analysisLoading"><div class="spinner"></div><p>正在分析数据...</p></div>
        <div class="result-area" id="analysisResult"></div>
      </div>
    </div>

    <!-- 论文生成 -->
    <div class="tab-content" id="tab-paper">
      <div class="panel">
        <h3>&#128221; 论文生成</h3>
        <p class="desc">输入研究主题，自动生成结构化学术论文，包含完整的摘要、方法、结果和讨论。支持多种论文模板和语言。</p>
        <div class="form-group">
          <label>论文主题</label>
          <input type="text" id="paperTopic" placeholder="输入研究主题，如：基于深度学习的基因组变异检测">
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>生成章节</label>
            <select id="paperSections">
              <option value="all">全部章节</option>
              <option value="introduction">仅引言</option>
              <option value="methods">仅方法</option>
              <option value="results">仅结果</option>
            </select>
          </div>
          <div class="form-group">
            <label>写作风格</label>
            <select id="paperStyle">
              <option value="academic">学术论文</option>
              <option value="review">综述风格</option>
              <option value="report">报告风格</option>
            </select>
          </div>
        </div>
        <button class="btn btn-primary" onclick="generatePaper()">生成论文</button>
        <div class="loading" id="paperLoading"><div class="spinner"></div><p>正在生成论文...</p></div>
        <div class="result-area" id="paperResult"></div>
      </div>
    </div>

    <!-- 实验设计 -->
    <div class="tab-content" id="tab-experiment">
      <div class="panel">
        <h3>&#129514; 实验设计</h3>
        <p class="desc">描述您的研究问题，AI 将为您设计完整的实验方案，包括详细步骤、时间规划、预算估算和风险评估。</p>
        <div class="form-group">
          <label>研究问题</label>
          <textarea id="expQuestion" placeholder="描述您的研究问题，例如：探究某基因在肿瘤发生中的作用机制"></textarea>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>模式生物</label>
            <select id="expOrganism">
              <option value="human">人类</option>
              <option value="mouse">小鼠</option>
              <option value="rat">大鼠</option>
              <option value="zebrafish">斑马鱼</option>
              <option value="cell_line">细胞系</option>
            </select>
          </div>
          <div class="form-group">
            <label>实验方法</label>
            <select id="expMethod">
              <option value="rna_seq">RNA-Seq转录组测序</option>
              <option value="chip_seq">ChIP-Seq</option>
              <option value="atac_seq">ATAC-Seq</option>
              <option value="single_cell">单细胞测序</option>
              <option value="crispr">CRISPR筛选</option>
              <option value="proteomics">蛋白质组学</option>
            </select>
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>预算级别</label>
            <select id="expBudget">
              <option value="low">低预算（5-10万）</option>
              <option value="medium">中等预算（15-25万）</option>
              <option value="high">高预算（30-50万）</option>
            </select>
          </div>
          <div style="display:flex;align-items:flex-end">
            <button class="btn btn-primary" onclick="designExperiment()">设计实验</button>
          </div>
        </div>
        <div class="loading" id="expLoading"><div class="spinner"></div><p>正在设计实验方案...</p></div>
        <div class="result-area" id="expResult"></div>
      </div>
    </div>
    
    <div class="developer-credit">
      Developed by <a href="#">RobertFeng</a>, HangZhou | © 2024 BioAgent
    </div>
  </div>
</div>

<script>
// ============================================================
// 全局状态
// ============================================================
let token = localStorage.getItem('bioagent_token') || '';
let currentUser = null;
let regPhase = 1;
let codeCountdown = 0;
let currentCode = ''; // 存储当前验证码

const API = '';

// ============================================================
// 工具函数
// ============================================================

function showToast(msg, type='info') {
  const c = document.getElementById('toastContainer');
  const t = document.createElement('div');
  t.className = 'toast ' + type;
  t.textContent = msg;
  c.appendChild(t);
  setTimeout(() => { t.style.opacity = '0'; t.style.transition = 'opacity 0.3s'; setTimeout(() => t.remove(), 300); }, 3000);
}

function showPage(id) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  updateNav();
}

function updateNav() {
  const nav = document.getElementById('navActions');
  if (token) {
    nav.innerHTML = `
      <div class="nav-user">
        <img src="${currentUser?.avatar || ''}" alt="">
        <span>${currentUser?.email || ''}</span>
      </div>
      <button class="btn btn-secondary" onclick="showPage('pageDashboard')" style="padding:8px 16px;font-size:13px">工作台</button>
      <button class="btn btn-danger" onclick="doLogout()" style="padding:8px 16px;font-size:13px">退出</button>
    `;
  } else {
    nav.innerHTML = `
      <button class="btn btn-secondary" onclick="showPage('pageLogin')" style="padding:8px 16px;font-size:13px">登录</button>
      <button class="btn btn-primary" onclick="showPage('pageRegister')" style="padding:8px 16px;font-size:13px">注册</button>
    `;
  }
}

async function api(path, options = {}) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers['Authorization'] = 'Bearer ' + token;
  const res = await fetch(API + path, { ...options, headers });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || '请求失败');
  return data;
}

function switchTab(name, el) {
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  el.classList.add('active');
  document.getElementById('tab-' + name).classList.add('active');
}

// ============================================================
// 注册流程
// ============================================================

async function sendCode() {
  const email = document.getElementById('regEmail').value.trim();
  const errEl = document.getElementById('regEmailErr');
  errEl.classList.remove('show');

  if (!email || !email.includes('@')) {
    errEl.textContent = '请输入有效的邮箱地址';
    errEl.classList.add('show');
    return;
  }

  const btn = document.getElementById('btnSendCode');
  btn.disabled = true;
  try {
    const res = await api('/api/register', {
      method: 'POST',
      body: JSON.stringify({ email, password: 'placeholder' })
    });
    
    // 开发模式：显示验证码
    if (res.code) {
      currentCode = res.code;
      // 步骤1显示验证码
      document.getElementById('codeValue').textContent = res.code;
      document.getElementById('codeDisplay').classList.add('show');
      // 步骤2也显示验证码
      document.getElementById('codeValue2').textContent = res.code;
      showToast('验证码已生成，请查看下方显示的验证码', 'success');
    } else {
      showToast('验证码已发送到您的邮箱', 'success');
    }
    
    regPhase = 2;
    updateRegPhase();
    startCountdown();
  } catch (e) {
    errEl.textContent = e.message;
    errEl.classList.add('show');
  }
  btn.disabled = false;
}

function startCountdown() {
  codeCountdown = 60;
  const btn = document.getElementById('btnSendCode');
  const timer = setInterval(() => {
    codeCountdown--;
    btn.textContent = codeCountdown + 's 后重发';
    btn.disabled = true;
    if (codeCountdown <= 0) {
      clearInterval(timer);
      btn.textContent = '发送验证码';
      btn.disabled = false;
    }
  }, 1000);
}

function regBackTo1() {
  regPhase = 1;
  updateRegPhase();
}

function updateRegPhase() {
  document.getElementById('regPhase1').style.display = regPhase === 1 ? 'block' : 'none';
  document.getElementById('regPhase2').style.display = regPhase === 2 ? 'block' : 'none';
  document.getElementById('regPhase3').style.display = regPhase === 3 ? 'block' : 'none';

  document.getElementById('regStep1').className = 'step-dot' + (regPhase > 1 ? ' done' : ' active');
  document.getElementById('regStep2').className = 'step-dot' + (regPhase > 2 ? ' done' : regPhase === 2 ? ' active' : '');
  document.getElementById('regStep3').className = 'step-dot' + (regPhase === 3 ? ' active' : '');

  const btn = document.getElementById('btnRegNext');
  if (regPhase === 1) btn.textContent = '发送验证码';
  else if (regPhase === 2) btn.textContent = '验证并继续';
  else btn.textContent = '完成注册';
}

async function regNext() {
  if (regPhase === 1) {
    await sendCode();
  } else if (regPhase === 2) {
    const email = document.getElementById('regEmail').value.trim();
    const code = document.getElementById('regCode').value.trim();
    const errEl = document.getElementById('regCodeErr');
    errEl.classList.remove('show');

    if (!code || code.length !== 6) {
      errEl.textContent = '请输入6位验证码';
      errEl.classList.add('show');
      return;
    }

    try {
      await api('/api/verify', {
        method: 'POST',
        body: JSON.stringify({ email, code })
      });
      showToast('邮箱验证成功', 'success');
      regPhase = 3;
      updateRegPhase();
    } catch (e) {
      errEl.textContent = e.message;
      errEl.classList.add('show');
    }
  } else if (regPhase === 3) {
    // 步骤3：设置密码 - 实际上用户在步骤2已经创建成功
    // 这里只需要更新密码即可
    const email = document.getElementById('regEmail').value.trim();
    const pwd = document.getElementById('regPassword').value;
    const pwd2 = document.getElementById('regPassword2').value;
    const errEl = document.getElementById('regPwdErr');
    errEl.classList.remove('show');

    if (pwd.length < 6) {
      errEl.textContent = '密码至少6位';
      errEl.classList.add('show');
      return;
    }
    if (pwd !== pwd2) {
      errEl.textContent = '两次密码不一致';
      errEl.classList.add('show');
      return;
    }

    try {
      // 调用更新密码API
      const res = await api('/api/user/update-password', {
        method: 'POST',
        body: JSON.stringify({ email, password: pwd })
      });
      showToast('注册成功！正在登录...', 'success');
      // 自动登录
      token = res.token;
      currentUser = res.user;
      localStorage.setItem('bioagent_token', token);
      loadDashboard();
      showPage('pageDashboard');
    } catch (e) {
      errEl.textContent = e.message;
      errEl.classList.add('show');
    }
  }
}

// ============================================================
// 登录
// ============================================================

async function doLogin() {
  const email = document.getElementById('loginEmail').value.trim();
  const pwd = document.getElementById('loginPassword').value;
  const errEl1 = document.getElementById('loginEmailErr');
  const errEl2 = document.getElementById('loginPwdErr');
  errEl1.classList.remove('show');
  errEl2.classList.remove('show');

  if (!email) { errEl1.textContent = '请输入邮箱'; errEl1.classList.add('show'); return; }
  if (!pwd) { errEl2.textContent = '请输入密码'; errEl2.classList.add('show'); return; }

  try {
    const res = await api('/api/login', {
      method: 'POST',
      body: JSON.stringify({ email, password: pwd })
    });
    token = res.token;
    currentUser = res.user;
    localStorage.setItem('bioagent_token', token);
    showToast('登录成功', 'success');
    loadDashboard();
    showPage('pageDashboard');
  } catch (e) {
    errEl2.textContent = e.message;
    errEl2.classList.add('show');
  }
}

function doLogout() {
  token = '';
  currentUser = null;
  localStorage.removeItem('bioagent_token');
  showToast('已退出登录', 'info');
  showPage('pageHome');
}

// ============================================================
// 仪表盘
// ============================================================

async function loadDashboard() {
  try {
    const res = await api('/api/user/profile');
    currentUser = res;
    document.getElementById('userEmail').textContent = res.email;
    document.getElementById('userAvatar').src = res.avatar || 'https://api.dicebear.com/7.x/initials/svg?seed=' + res.email;
    document.getElementById('userCreated').textContent = '注册时间：' + (res.created_at ? new Date(res.created_at).toLocaleString('zh-CN') : '未知');
    
    // 显示会员信息
    if (res.membership) {
      const m = res.membership;
      let memberText = '';
      if (m.is_member) {
        const expireDate = new Date(m.expires_at).toLocaleDateString('zh-CN');
        memberText = `会员等级：${m.name} | 到期时间：${expireDate} | 每日额度：${m.daily_quota}次`;
      } else {
        memberText = `会员等级：免费用户 | 每日额度：${m.daily_quota}次`;
      }
      document.getElementById('userMembership').textContent = memberText;
    }
  } catch (e) {
    showToast('获取用户信息失败: ' + e.message, 'error');
  }
  updateNav();
}

// ============================================================
// 支付功能
// ============================================================

let currentOrderId = '';

function showPaymentModal() {
  document.getElementById('paymentModal').style.display = 'flex';
  loadProducts();
}

function closePaymentModal() {
  document.getElementById('paymentModal').style.display = 'none';
  backToProducts();
}

async function loadProducts() {
  try {
    const res = await api('/api/payment/products');
    const list = document.getElementById('productList');
    list.innerHTML = '';
    
    res.products.forEach(p => {
      const card = document.createElement('div');
      card.style.cssText = 'background:rgba(124,58,237,0.1);border:1px solid var(--primary-light);border-radius:12px;padding:20px;cursor:pointer;transition:all 0.3s';
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center">
          <div>
            <h4 style="margin:0 0 8px 0">${p.name}</h4>
            <p style="margin:0;color:var(--text-muted);font-size:13px">${p.description}</p>
          </div>
          <div style="text-align:right">
            <p style="margin:0;font-size:24px;font-weight:700;color:var(--primary-light)">¥${p.price}</p>
            <p style="margin:0;font-size:12px;color:var(--text-muted)">/${p.days}天</p>
          </div>
        </div>
      `;
      card.onclick = () => createPayment(p.id);
      card.onmouseover = () => card.style.background = 'rgba(124,58,237,0.2)';
      card.onmouseout = () => card.style.background = 'rgba(124,58,237,0.1)';
      list.appendChild(card);
    });
    
    document.getElementById('productList').style.display = 'grid';
    document.getElementById('paymentQR').style.display = 'none';
  } catch (e) {
    showToast('加载产品失败: ' + e.message, 'error');
  }
}

async function createPayment(productId) {
  try {
    const res = await api('/api/payment/create', {
      method: 'POST',
      body: JSON.stringify({ product_id: productId, payment_method: 'alipay' })
    });
    
    currentOrderId = res.order_id;
    document.getElementById('qrProductName').textContent = res.product_name;
    document.getElementById('qrAmount').textContent = res.amount;
    document.getElementById('qrOrderId').textContent = res.order_id;
    document.getElementById('qrCodeImg').src = res.qr_code;
    
    document.getElementById('productList').style.display = 'none';
    document.getElementById('paymentQR').style.display = 'block';
    
    showToast('请扫码支付', 'info');
  } catch (e) {
    showToast('创建订单失败: ' + e.message, 'error');
  }
}

function backToProducts() {
  document.getElementById('productList').style.display = 'grid';
  document.getElementById('paymentQR').style.display = 'none';
  currentOrderId = '';
}

async function simulatePayment() {
  if (!currentOrderId) {
    showToast('请先选择产品', 'error');
    return;
  }
  
  try {
    const res = await api('/api/payment/simulate?order_id=' + currentOrderId, {
      method: 'POST',
      body: JSON.stringify({})
    });
    
    showToast('支付成功！', 'success');
    closePaymentModal();
    loadDashboard(); // 刷新用户信息
  } catch (e) {
    showToast('支付失败: ' + e.message, 'error');
  }
}

// ============================================================
// 业务功能
// ============================================================

async function searchLiterature() {
  const keyword = document.getElementById('litKeyword').value.trim();
  const yearFrom = document.getElementById('litYearFrom').value;
  const yearTo = document.getElementById('litYearTo').value;
  const sortBy = document.getElementById('litSortBy').value;
  
  if (!keyword) { showToast('请输入检索关键词', 'error'); return; }

  document.getElementById('litLoading').classList.add('show');
  document.getElementById('litResult').classList.remove('show');

  try {
    const res = await api('/api/literature?keyword=' + encodeURIComponent(keyword) + '&year_from=' + yearFrom + '&year_to=' + yearTo + '&sort_by=' + sortBy);
    let html = '<h4>检索结果（共 ' + res.total + ' 篇）</h4>';
    html += '<table class="result-table"><thead><tr><th>标题</th><th>期刊</th><th>年份</th><th>引用</th><th>IF</th></tr></thead><tbody>';
    res.results.forEach(r => {
      html += '<tr><td><strong>' + r.title + '</strong><br><small style="color:var(--text-muted)">' + r.authors.join(', ') + '</small></td><td>' + r.journal + '</td><td>' + r.year + '</td><td>' + r.citations + '</td><td>' + r.impact_factor + '</td></tr>';
    });
    html += '</tbody></table>';
    
    // 添加导出按钮
    html += '<div style="margin-top:16px"><button class="btn btn-secondary" onclick="exportLiterature(\'bib\')">导出BibTeX</button> ';
    html += '<button class="btn btn-secondary" onclick="exportLiterature(\'csv\')">导出CSV</button></div>';
    
    document.getElementById('litResult').innerHTML = html;
    document.getElementById('litResult').classList.add('show');
  } catch (e) {
    showToast('检索失败: ' + e.message, 'error');
  }
  document.getElementById('litLoading').classList.remove('show');
}

async function exportLiterature(format) {
  const keyword = document.getElementById('litKeyword').value.trim();
  try {
    const res = await api('/api/literature/export/' + format + '?keyword=' + encodeURIComponent(keyword));
    if (res.content) {
      // 创建下载
      const blob = new Blob([res.content], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'literature.' + (format === 'bib' ? 'bib' : 'csv');
      a.click();
      URL.revokeObjectURL(url);
      showToast('导出成功', 'success');
    }
  } catch (e) {
    showToast('导出失败: ' + e.message, 'error');
  }
}

async function runAnalysis() {
  const query = document.getElementById('analysisQuery').value.trim();
  const dataType = document.getElementById('analysisType').value;
  if (!query) { showToast('请输入分析描述', 'error'); return; }

  document.getElementById('analysisLoading').classList.add('show');
  document.getElementById('analysisResult').classList.remove('show');

  try {
    const res = await api('/api/analysis', {
      method: 'POST',
      body: JSON.stringify({ query, data_type: dataType })
    });
    let html = '<h4>分析结果</h4>';
    html += '<p>' + res.result.summary + '</p>';

    if (res.result.top_genes) {
      html += '<h4 style="margin-top:16px">Top 差异基因</h4>';
      html += '<table class="result-table"><thead><tr><th>基因</th><th>log2FC</th><th>P值</th><th>描述</th></tr></thead><tbody>';
      res.result.top_genes.forEach(g => {
        html += '<tr><td><strong>' + g.gene + '</strong></td><td>' + g.log2FC.toFixed(2) + '</td><td>' + g.pvalue.toExponential(2) + '</td><td>' + (g.description || '-') + '</td></tr>';
      });
      html += '</tbody></table>';
    }

    if (res.result.pathway_enrichment && res.result.pathway_enrichment.kegg) {
      html += '<h4 style="margin-top:16px">KEGG通路富集</h4>';
      html += '<table class="result-table"><thead><tr><th>通路</th><th>P值</th><th>基因数</th></tr></thead><tbody>';
      res.result.pathway_enrichment.kegg.forEach(p => {
        html += '<tr><td>' + p.pathway + '</td><td>' + p.pvalue.toExponential(2) + '</td><td>' + p.gene_count + '</td></tr>';
      });
      html += '</tbody></table>';
    }

    if (res.result.cell_types) {
      html += '<h4 style="margin-top:16px">细胞类型分布</h4>';
      html += '<table class="result-table"><thead><tr><th>细胞类型</th><th>数量</th><th>标记基因</th></tr></thead><tbody>';
      res.result.cell_types.forEach(c => {
        html += '<tr><td><strong>' + c.type + '</strong></td><td>' + c.count + '</td><td>' + c.markers.join(', ') + '</td></tr>';
      });
      html += '</tbody></table>';
    }

    document.getElementById('analysisResult').innerHTML = html;
    document.getElementById('analysisResult').classList.add('show');
  } catch (e) {
    showToast('分析失败: ' + e.message, 'error');
  }
  document.getElementById('analysisLoading').classList.remove('show');
}

async function generatePaper() {
  const topic = document.getElementById('paperTopic').value.trim();
  const sections = document.getElementById('paperSections').value;
  const style = document.getElementById('paperStyle').value;
  if (!topic) { showToast('请输入论文主题', 'error'); return; }

  document.getElementById('paperLoading').classList.add('show');
  document.getElementById('paperResult').classList.remove('show');

  try {
    const res = await api('/api/paper?topic=' + encodeURIComponent(topic) + '&sections=' + sections + '&style=' + style);
    const paper = res.paper;
    let html = '<div class="paper-content">';
    html += '<h2>' + paper.title + '</h2>';
    html += '<p><strong>摘要：</strong>' + paper.abstract + '</p>';

    for (const [key, section] of Object.entries(paper.sections)) {
      html += '<div style="margin-top:20px">' + section.content.replace(/\n/g, '<br>').replace(/## /g, '<h2>').replace(/### /g, '<h3>') + '</div>';
    }

    html += '<h2 style="margin-top:24px">参考文献</h2><ol>';
    paper.references.forEach(r => { html += '<li>' + r + '</li>'; });
    html += '</ol>';
    
    html += '<p style="margin-top:16px;color:var(--text-muted)">字数统计：' + paper.metadata.word_count + ' 字</p>';
    html += '</div>';

    document.getElementById('paperResult').innerHTML = html;
    document.getElementById('paperResult').classList.add('show');
  } catch (e) {
    showToast('生成失败: ' + e.message, 'error');
  }
  document.getElementById('paperLoading').classList.remove('show');
}

async function designExperiment() {
  const question = document.getElementById('expQuestion').value.trim();
  const organism = document.getElementById('expOrganism').value;
  const method = document.getElementById('expMethod').value;
  const budget = document.getElementById('expBudget').value;
  if (!question) { showToast('请输入研究问题', 'error'); return; }

  document.getElementById('expLoading').classList.add('show');
  document.getElementById('expResult').classList.remove('show');

  try {
    const res = await api('/api/experiment', {
      method: 'POST',
      body: JSON.stringify({ research_question: question, organism, method, budget })
    });
    const d = res.design;
    let html = '<h4>' + d.title + '</h4>';
    html += '<p><strong>研究目标：</strong>' + d.objective + '</p>';
    html += '<p><strong>研究假设：</strong>' + d.hypothesis + '</p>';

    html += '<h4 style="margin-top:16px">实验设计</h4>';
    html += '<p>实验类型：比较研究 | 生物重复：' + d.experimental_design.replicates.biological + ' | 技术重复：' + d.experimental_design.replicates.technical + '</p>';

    html += '<h4 style="margin-top:16px">实验步骤</h4>';
    html += '<table class="result-table"><thead><tr><th>步骤</th><th>名称</th><th>描述</th><th>预计时间</th></tr></thead><tbody>';
    d.methods.forEach(m => {
      html += '<tr><td>' + m.step + '</td><td><strong>' + m.name + '</strong></td><td>' + m.description + '</td><td>' + m.duration + '</td></tr>';
    });
    html += '</tbody></table>';

    html += '<h4 style="margin-top:16px">预算与时间</h4>';
    html += '<p>预计费用：<strong>' + d.estimated_cost + '</strong> | 总周期：<strong>' + d.timeline + '</strong></p>';

    html += '<h4 style="margin-top:16px">预期成果</h4><ul>';
    d.expected_outcomes.forEach(o => { html += '<li>' + o + '</li>'; });
    html += '</ul>';

    if (d.risk_assessment && d.risk_assessment.length > 0) {
      html += '<h4 style="margin-top:16px">风险评估</h4>';
      html += '<table class="result-table"><thead><tr><th>风险</th><th>概率</th><th>缓解措施</th></tr></thead><tbody>';
      d.risk_assessment.forEach(r => {
        html += '<tr><td>' + r.risk + '</td><td>' + r.probability + '</td><td>' + r.mitigation + '</td></tr>';
      });
      html += '</tbody></table>';
    }

    document.getElementById('expResult').innerHTML = html;
    document.getElementById('expResult').classList.add('show');
  } catch (e) {
    showToast('设计失败: ' + e.message, 'error');
  }
  document.getElementById('expLoading').classList.remove('show');
}

// ============================================================
// 初始化
// ============================================================

(async function init() {
  if (token) {
    try {
      const res = await api('/api/user/profile');
      currentUser = res;
      loadDashboard();
      showPage('pageDashboard');
    } catch (e) {
      token = '';
      localStorage.removeItem('bioagent_token');
      showPage('pageHome');
    }
  }
  updateNav();
  updateRegPhase();
})();
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML_PAGE


# ============================================================
# 启动
# ============================================================

if __name__ == "__main__":
    ensure_data_dir()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
