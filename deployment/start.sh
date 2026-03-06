#!/bin/bash
# Crawler SaaS Platform - 本地部署脚本

set -e

echo "🐳 Crawler SaaS Platform 本地部署"
echo "=================================="

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装"
    echo "请先安装 Docker: sudo apt install docker.io docker-compose"
    exit 1
fi

# 检查 docker-compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose 未安装"
    exit 1
fi

echo "✅ Docker 已安装"

# 进入部署目录
cd "$(dirname "$0")/deployment"

# 创建环境变量文件
if [ ! -f .env ]; then
    echo "📝 创建环境变量文件..."
    cat > .env << 'EOF'
# Database
POSTGRES_USER=crawler_user
POSTGRES_PASSWORD=password
POSTGRES_DB=crawler_db

# Redis
REDIS_PASSWORD=

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin

# JWT Secret
SECRET_KEY=your-super-secret-key-change-in-production

# OpenAI (可选，用于 AI 爬虫)
# OPENAI_API_KEY=sk-xxx
EOF
    echo "✅ 环境变量文件已创建"
fi

# 启动服务
echo "🚀 启动服务..."
docker-compose up -d

echo ""
echo "✅ 部署完成!"
echo ""
echo "📋 服务地址:"
echo "   - API:     http://localhost:8000"
echo "   - Docs:    http://localhost:8000/docs"
echo "   - MinIO:   http://localhost:9000"
echo "   - MinIO Console: http://localhost:9001"
echo "   - Postgres: localhost:5432"
echo ""
echo "🛑 停止服务: docker-compose down"
echo "📜 查看日志: docker-compose logs -f"
