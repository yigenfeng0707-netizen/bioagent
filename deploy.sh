#!/bin/bash
# BioAgent 快速部署脚本
# 使用方法: curl -fsSL https://your-domain.com/deploy.sh | bash

set -e

echo "🚀 BioAgent 快速部署脚本"
echo "=========================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then 
   echo -e "${RED}请使用 root 用户运行此脚本${NC}"
   exit 1
fi

# 获取服务器IP
SERVER_IP=$(curl -s ifconfig.me)
echo -e "${GREEN}服务器IP: $SERVER_IP${NC}"

# 1. 更新系统
echo -e "${YELLOW}[1/8] 更新系统...${NC}"
apt update && apt upgrade -y

# 2. 安装必要工具
echo -e "${YELLOW}[2/8] 安装必要工具...${NC}"
apt install -y curl wget git vim ufw fail2ban

# 3. 安装Docker
echo -e "${YELLOW}[3/8] 安装Docker...${NC}"
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com | sh
    systemctl enable docker
    systemctl start docker
else
    echo -e "${GREEN}Docker已安装${NC}"
fi

# 4. 安装Docker Compose
echo -e "${YELLOW}[4/8] 安装Docker Compose...${NC}"
if ! command -v docker-compose &> /dev/null; then
    apt install -y docker-compose
else
    echo -e "${GREEN}Docker Compose已安装${NC}"
fi

# 5. 创建应用目录
echo -e "${YELLOW}[5/8] 创建应用目录...${NC}"
mkdir -p /opt/bioagent
cd /opt/bioagent

# 6. 创建docker-compose.yml
echo -e "${YELLOW}[6/8] 创建配置文件...${NC}"
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: bioagent-app
    ports:
      - "8000:8000"
    environment:
      - APP_MODE=beta
      - FREE_QUOTA=100
      - REQUIRE_LOGIN=false
      - ENABLE_PAYMENT=false
      - OPENAI_API_KEY=${OPENAI_API_KEY:-}
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped
    networks:
      - bioagent-network

  nginx:
    image: nginx:alpine
    container_name: bioagent-nginx
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - app
    restart: unless-stopped
    networks:
      - bioagent-network

networks:
  bioagent-network:
    driver: bridge
EOF

# 7. 创建Nginx配置
cat > nginx.conf << 'EOF'
server {
    listen 80;
    server_name _;
    
    location / {
        proxy_pass http://app:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /usr/share/nginx/html/static;
        expires 30d;
    }
}
EOF

# 8. 创建Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制代码
COPY . .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD ["uvicorn", "src.bioagent.sync.api:app", "--host", "0.0.0.0", "--port", "8000"]
EOF

# 9. 配置防火墙
echo -e "${YELLOW}[7/8] 配置防火墙...${NC}"
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 8000/tcp
ufw --force enable

# 10. 配置Fail2ban
echo -e "${YELLOW}[8/8] 配置Fail2ban...${NC}"
systemctl enable fail2ban
systemctl start fail2ban

# 11. 启动应用
echo -e "${YELLOW}启动BioAgent应用...${NC}"
docker-compose up -d

# 12. 等待应用启动
sleep 5

# 13. 检查应用状态
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✅ BioAgent 部署成功！${NC}"
    echo ""
    echo -e "${GREEN}访问地址:${NC}"
    echo -e "  http://$SERVER_IP"
    echo -e "  http://$SERVER_IP:8000"
    echo ""
    echo -e "${YELLOW}管理命令:${NC}"
    echo -e "  查看日志: docker-compose logs -f"
    echo -e "  停止服务: docker-compose down"
    echo -e "  重启服务: docker-compose restart"
    echo ""
    echo -e "${YELLOW}配置文件位置: /opt/bioagent/${NC}"
else
    echo -e "${RED}❌ 应用启动失败，请检查日志${NC}"
    echo -e "查看日志: docker-compose logs"
    exit 1
fi
