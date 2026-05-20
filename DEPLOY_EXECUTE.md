# BioAgent 部署执行手册

## 🚀 立即执行步骤

### Step 1: 获取免费服务器（5分钟）

**打开浏览器，访问：**
```
https://www.aliyun.com/daily-act/ecs/free
```

**点击"立即试用"，选择配置：**
- 实例规格：ecs.t6-c1m2.large（2核4G）
- 操作系统：Ubuntu 22.04 64位
- 地域：华东1（杭州）
- 时长：3个月

**完成实名认证：**
- 上传身份证正反面
- 等待审核通过（通常几分钟）

**记录以下信息：**
- 服务器公网IP：_____________
- 用户名：root
- 密码：_____________

---

### Step 2: 连接服务器并部署（10分钟）

**Windows用户：**
1. 下载 PuTTY 或 Windows Terminal
2. 打开终端，执行：

```bash
ssh root@你的服务器IP
```

**Mac/Linux用户：**
```bash
ssh root@你的服务器IP
```

**连接后执行以下命令：**

```bash
# 1. 更新系统
apt update && apt upgrade -y

# 2. 安装Docker
curl -fsSL https://get.docker.com | sh
systemctl enable docker
systemctl start docker

# 3. 安装Docker Compose
apt install -y docker-compose

# 4. 创建应用目录
mkdir -p /opt/bioagent
cd /opt/bioagent

# 5. 下载项目代码
git clone https://github.com/yourusername/bioagent.git .
# 如果没有git，使用：
# apt install -y git

# 6. 或者手动上传代码后执行：
cd /opt/bioagent

# 7. 创建环境变量文件
cat > .env << 'EOF'
APP_MODE=beta
FREE_QUOTA=100
REQUIRE_LOGIN=false
ENABLE_PAYMENT=false
OPENAI_API_KEY=your-openai-api-key-here
EOF

# 8. 启动应用
docker-compose up -d

# 9. 查看日志
docker-compose logs -f
```

---

### Step 3: 验证部署（2分钟）

**在浏览器访问：**
```
http://你的服务器IP:8000
```

**应该看到：**
- BioAgent 欢迎页面
- 或 API 文档页面

**测试API：**
```bash
curl http://你的服务器IP:8000/health
```

**预期返回：**
```json
{"status": "ok", "version": "0.1.0"}
```

---

### Step 4: 配置防火墙（3分钟）

```bash
# 安装防火墙
apt install -y ufw

# 配置规则
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 8000/tcp  # App

# 启用防火墙
ufw --force enable

# 查看状态
ufw status
```

---

### Step 5: 启动免费公测

**配置免费模式：**

编辑 `src/bioagent/config.py`：

```python
# 添加免费公测配置
BETA_CONFIG = {
    "mode": "beta",
    "free_quota": 100,  # 每天免费100次
    "require_login": False,  # 无需登录
    "enable_payment": False,  # 关闭支付
}
```

**重启服务：**
```bash
docker-compose restart
```

---

## 📊 部署后检查清单

### 功能测试

- [ ] 首页可以访问
- [ ] 文献检索功能正常
- [ ] 数据分析功能正常
- [ ] 无报错日志

### 性能检查

```bash
# 检查容器状态
docker-compose ps

# 检查资源使用
docker stats

# 检查日志
docker-compose logs --tail=100
```

---

## 📢 推广发布

### 发布文案

```
🎉 BioAgent 免费公测开始啦！

AI驱动的生物信息学研究助手

✅ 一键文献检索（PubMed/bioRxiv）
✅ 智能数据分析
✅ 论文生成辅助
✅ 实验设计建议

💯 完全免费，无需注册！

🔗 立即体验：http://你的服务器IP:8000

欢迎反馈问题和建议！
```

### 发布渠道

1. **小木虫论坛** - http://muchong.com/
2. **丁香园** - https://www.dxy.cn/
3. **知乎** - 搜索"生物信息学"话题
4. **生物信息学QQ群**

---

## 🔧 常见问题

### Q1: 部署失败怎么办？

```bash
# 查看错误日志
docker-compose logs

# 重启服务
docker-compose down
docker-compose up -d

# 重新构建
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Q2: 如何更新代码？

```bash
cd /opt/bioagent
git pull
docker-compose down
docker-compose up -d --build
```

### Q3: 如何备份数据？

```bash
# 备份脚本
tar -czf backup-$(date +%Y%m%d).tar.gz /opt/bioagent/data
```

### Q4: 服务器到期怎么办？

```bash
# 方案1：续费（约¥100-150/月）
# 方案2：迁移到阿贝云免费版
# 方案3：重新注册账号领取免费试用
```

---

## 📈 监控命令

```bash
# 实时查看日志
docker-compose logs -f

# 查看容器状态
docker-compose ps

# 查看资源使用
docker stats

# 查看网络连接
netstat -tlnp

# 查看磁盘使用
df -h
```

---

## 🆘 紧急联系

如果遇到问题：
1. 查看日志：`docker-compose logs`
2. 重启服务：`docker-compose restart`
3. 重新部署：执行Step 2的命令

---

**预计总耗时：20分钟**
**预计总成本：¥0（前3个月）**

**立即开始执行Step 1！**
