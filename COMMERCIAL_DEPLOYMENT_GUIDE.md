# BioAgent 商业化部署完整指南

## 📋 目录

1. [架构概述](#架构概述)
2. [支付集成](#支付集成)
3. [用户认证系统](#用户认证系统)
4. [部署方案](#部署方案)
5. [商业运营](#商业运营)
6. [法律合规](#法律合规)

---

## 架构概述

### 商业化架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        客户端层                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Web界面  │  │ 小程序   │  │ 移动端   │  │  API调用 │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      API网关层 (Nginx)                       │
│         SSL终止 / 负载均衡 / 限流 / 请求路由                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     应用服务层 (FastAPI)                     │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │  用户认证   │ │  支付服务   │ │  核心服务   │           │
│  │   Auth API  │ │ Payment API │ │ BioAgent API│           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      数据存储层                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ PostgreSQL│  │  Redis   │  │  MinIO   │  │Elasticsearch│
│  │ 用户数据  │  │  缓存    │  │  文件存储 │  │  日志搜索  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 支付集成

### 支持的支付方式

| 支付方式 | 适用场景 | 费率 | 特点 |
|---------|---------|------|------|
| 支付宝当面付 | PC网站扫码 | 0.6% | 个人可签约，门槛低 |
| 微信支付Native | PC网站扫码 | 0.6% | 需要企业资质 |
| 微信支付JSAPI | 微信公众号/小程序 | 0.6% | 需要企业资质 |

### 支付宝接入步骤

#### 1. 注册支付宝开放平台账号

1. 访问 [支付宝开放平台](https://open.alipay.com/)
2. 使用企业支付宝账号登录
3. 完成实名认证

#### 2. 创建应用

1. 进入"控制台" → "创建应用"
2. 选择"网页&移动应用"
3. 应用名称：BioAgent科研助手
4. 应用类型：生活服务

#### 3. 签约当面付

1. 应用详情页 → "产品绑定"
2. 搜索"当面付"并添加
3. 提交资料等待审核（1-3个工作日）

#### 4. 配置密钥

```bash
# 生成RSA2密钥对
openssl genrsa -out app_private_key.pem 2048
openssl rsa -in app_private_key.pem -pubout -out app_public_key.pem
```

#### 5. 配置应用

在支付宝开放平台设置：
- 应用公钥（上传 `app_public_key.pem`）
- 应用网关：`https://your-domain.com/api/v1/payments/alipay/notify`
- 授权回调地址：`https://your-domain.com/auth/callback`

### 微信支付接入步骤

#### 1. 注册微信支付商户号

1. 访问 [微信支付商户平台](https://pay.weixin.qq.com/)
2. 提交企业资料申请
3. 审核通过后获取商户号（mch_id）

#### 2. 配置API密钥

1. 商户平台 → 账户中心 → API安全
2. 设置APIv3密钥
3. 下载API证书

#### 3. 配置Native支付

产品中心 → Native支付 → 申请开通

### 配置文件

创建 `config.payment.yaml`：

```yaml
# 支付宝配置
alipay:
  app_id: "2024XXXXXXXXXXXX"
  private_key: |
    -----BEGIN RSA PRIVATE KEY-----
    MIIEpAIBAAKCAQEA...
    -----END RSA PRIVATE KEY-----
  alipay_public_key: |
    -----BEGIN PUBLIC KEY-----
    MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...
    -----END PUBLIC KEY-----
  sandbox: false  # 生产环境设为false
  callback_url: "https://bioagent.com/api/v1/payments/alipay/notify"

# 微信支付配置
wechat:
  mch_id: "1234567890"
  mch_key: "YourAPIKeyHere"
  app_id: "wx1234567890abcdef"
  cert_path: "/path/to/apiclient_cert.pem"
  key_path: "/path/to/apiclient_key.pem"
  callback_url: "https://bioagent.com/api/v1/payments/wechat/notify"

# 定价配置
pricing:
  tiers:
    free:
      name: "免费版"
      price: 0
      quota: 10
      features:
        - "基础文献检索"
        - "简单数据分析"
    
    basic:
      name: "基础版"
      price: 99
      quota: 100
      features:
        - "高级文献检索"
        - "完整数据分析"
        - "论文生成"
    
    pro:
      name: "专业版"
      price: 299
      quota: 500
      features:
        - "全部基础版功能"
        - "实验设计"
        - "优先技术支持"
    
    enterprise:
      name: "企业版"
      price: 999
      quota: -1  # 无限
      features:
        - "全部功能"
        - "API访问"
        - "定制集成"
        - "SLA保障"
```

---

## 用户认证系统

### 订阅层级设计

```
┌─────────────────────────────────────────────────────────────┐
│                     订阅层级对比                             │
├──────────┬──────────┬──────────┬──────────┬───────────────┤
│   功能   │   免费   │   基础   │   专业   │    企业       │
├──────────┼──────────┼──────────┼──────────┼───────────────┤
│ 月额度   │   10次   │  100次   │  500次   │   无限        │
│ 文献检索 │    ✓     │    ✓     │    ✓     │     ✓         │
│ 数据分析 │   基础   │   完整   │   完整   │    完整       │
│ 论文生成 │    ✗     │    ✓     │    ✓     │     ✓         │
│ 实验设计 │    ✗     │    ✗     │    ✓     │     ✓         │
│ API访问  │    ✗     │    ✗     │    ✗     │     ✓         │
│ 价格/月  │   免费   │   ¥99    │   ¥299   │    ¥999       │
└──────────┴──────────┴──────────┴──────────┴───────────────┘
```

### API认证方式

#### 1. Session认证（Web端）

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "yourpassword"
}

# 响应
{
  "session_token": "eyJhbGciOiJIUzI1NiIs...",
  "expires_at": "2024-12-31T23:59:59Z",
  "user": {
    "user_id": "user_abc123",
    "email": "user@example.com",
    "tier": "pro"
  }
}
```

后续请求：
```http
GET /api/v1/analysis/run
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

#### 2. API Key认证（程序化访问）

```http
GET /api/v1/analysis/run
X-API-Key: bio_a1b2c3d4e5f6...
```

---

## 部署方案

### 方案一：Docker Compose（推荐初创）

#### 1. 创建 `docker-compose.yml`

```yaml
version: '3.8'

services:
  # 应用服务
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/bioagent
      - REDIS_URL=redis://redis:6379/0
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ALIPAY_APP_ID=${ALIPAY_APP_ID}
      - WECHAT_MCH_ID=${WECHAT_MCH_ID}
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - db
      - redis
    restart: unless-stopped

  # 数据库
  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=bioagent
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  # 缓存
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped

  # Nginx反向代理
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - app
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

#### 2. 创建 `Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 安装Python依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 3. 部署步骤

```bash
# 1. 克隆代码
git clone https://github.com/yourusername/bioagent.git
cd bioagent

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入配置

# 3. 启动服务
docker-compose up -d

# 4. 查看日志
docker-compose logs -f app

# 5. 数据库迁移
docker-compose exec app alembic upgrade head
```

### 方案二：Kubernetes（大规模）

#### 部署架构

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: bioagent-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: bioagent
  template:
    metadata:
      labels:
        app: bioagent
    spec:
      containers:
      - name: app
        image: your-registry/bioagent:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
```

### 方案三：云服务器（阿里云/腾讯云）

#### 推荐配置

| 用户规模 | 服务器配置 | 月费用估算 | 适用场景 |
|---------|-----------|-----------|---------|
| < 100人 | 2核4G | ¥200-300 | 初创/测试 |
| 100-1000人 | 4核8G | ¥500-800 | 小型商业 |
| 1000-10000人 | 8核16G + 负载均衡 | ¥2000-5000 | 中型商业 |
| > 10000人 | K8s集群 | ¥10000+ | 大型商业 |

#### 阿里云部署步骤

1. **购买ECS实例**
   - 推荐：ecs.c6.xlarge（4核8G）
   - 系统：Ubuntu 22.04 LTS
   - 带宽：5Mbps

2. **配置安全组**
   - 开放 80, 443, 8000 端口

3. **安装Docker**

```bash
# 安装Docker
curl -fsSL https://get.docker.com | sh

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

4. **配置域名和SSL**

```bash
# 安装Certbot
sudo apt install certbot python3-certbot-nginx

# 申请SSL证书
sudo certbot --nginx -d bioagent.com -d www.bioagent.com
```

---

## 商业运营

### 定价策略建议

#### 1. 免费试用策略
- 新用户注册送 20 次免费使用
- 邀请好友双方各得 10 次
- 每日签到送 1 次

#### 2. 订阅模式
- 月付：原价
- 年付：8折优惠
- 团队版（5人以上）：7折优惠

#### 3. 按量付费（可选）
- 超出额度后：¥0.5/次
- 适合用量不稳定的用户

### 营销推广

#### 1. 学术渠道
- 与高校图书馆合作
- 学术会议赞助
- 科研论坛推广

#### 2. 内容营销
- 发布使用教程
- 案例研究分享
- SEO优化

#### 3. 推荐奖励
- 推荐人获得 20% 佣金
- 被推荐人首月 5 折

### 客户支持

#### 支持渠道
- 在线客服（工作日 9:00-18:00）
- 邮件支持（24小时内回复）
- 知识库/FAQ
- 用户社区

#### SLA承诺（企业版）
- 99.9% 可用性保证
- 2小时内响应
- 专属客户经理

---

## 法律合规

### 必需资质

#### 1. 营业执照
- 公司类型：科技有限公司
- 经营范围：软件开发、技术服务、互联网信息服务

#### 2. ICP备案
- 在服务商处提交备案
- 提供营业执照、法人身份证等
- 审核周期：10-20个工作日

#### 3. 等保备案（可选）
- 二级等保：基础安全防护
- 三级等保：金融级安全（推荐）

### 用户协议

创建 `TERMS_OF_SERVICE.md`：

```markdown
# BioAgent 用户服务协议

## 1. 服务说明
BioAgent 是一款基于人工智能的生物信息学研究辅助工具...

## 2. 用户责任
- 不得将服务用于非法用途
- 不得破解、反编译软件
- 对生成内容自行负责

## 3. 知识产权
- 用户保留上传数据的知识产权
- 平台保留服务本身的知识产权
- 生成内容归用户所有

## 4. 免责声明
- AI生成内容仅供参考
- 不构成医疗或科研建议
- 用户应自行验证结果

## 5. 隐私政策
...
```

### 数据安全

#### 1. 数据加密
- 传输：TLS 1.3
- 存储：AES-256
- 密钥：HSM硬件加密

#### 2. 备份策略
- 实时备份到异地
- 每日全量备份
- 保留30天历史

#### 3. 审计日志
- 记录所有用户操作
- 保留180天
- 定期安全审计

---

## 成本估算

### 月度运营成本（1000用户）

| 项目 | 费用 | 说明 |
|-----|------|------|
| 服务器 | ¥800 | 阿里云ECS 4核8G |
| 数据库 | ¥300 | RDS PostgreSQL |
| 对象存储 | ¥100 | OSS存储费用 |
| CDN | ¥200 | 加速静态资源 |
| 域名+SSL | ¥50 | 每年分摊 |
| OpenAI API | ¥2000 | 按使用量 |
| 支付手续费 | ¥300 | 0.6%费率 |
| **总计** | **¥3750** | 约 ¥3.75/用户 |

### 收入预测

| 用户数 | 付费率 | ARPU | 月收入 |
|-------|--------|------|--------|
| 1000 | 10% | ¥150 | ¥15,000 |
| 5000 | 12% | ¥150 | ¥90,000 |
| 10000 | 15% | ¥150 | ¥225,000 |

---

## 快速启动清单

### 第1周：基础设施
- [ ] 注册公司/个体工商户
- [ ] 购买域名和服务器
- [ ] 配置DNS和SSL
- [ ] 部署基础服务

### 第2周：支付接入
- [ ] 申请支付宝当面付
- [ ] 申请微信支付商户号
- [ ] 配置支付回调
- [ ] 测试支付流程

### 第3周：功能完善
- [ ] 用户注册登录
- [ ] 订阅管理
- [ ] 使用统计
- [ ] 管理员后台

### 第4周：上线准备
- [ ] 用户协议和隐私政策
- [ ] ICP备案
- [ ] 安全审计
- [ ] 上线推广

---

## 技术支持

如有问题，请联系：
- 邮箱：support@bioagent.com
- 电话：400-XXX-XXXX

---

*文档版本: 1.0*  
*更新日期: 2026-05-19*
