#!/bin/bash

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 捕获信号以清理后台进程
cleanup() {
    echo -e "\n${BLUE}正在停止服务...${NC}"
    kill $(jobs -p) 2>/dev/null
    exit
}

trap cleanup SIGINT SIGTERM

echo -e "${GREEN}=== 启动 CCG 项目 (Fixed SSL & Mirror) ===${NC}"

# 1. 启动后端
echo -e "\n${BLUE}[Backend] 正在准备后端环境...${NC}"
cd backend

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 升级 pip (使用镜像)
echo "升级 pip..."
python -m pip install --upgrade pip -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

# 安装依赖 (使用阿里云镜像以解决 SSL 和网络问题)
echo "检查/安装依赖..."
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

if [ $? -ne 0 ]; then
    echo -e "${RED}[Backend] 依赖安装失败。请检查网络连接。${NC}"
    exit 1
fi

# 启动后端服务
echo -e "${GREEN}[Backend] 启动服务 (Port 8000)...${NC}"
python main.py &
BACKEND_PID=$!

# 返回根目录
cd ..

# 2. 启动前端
echo -e "\n${BLUE}[Frontend] 正在准备前端环境...${NC}"
cd frontend

# 安装依赖
if [ ! -d "node_modules" ]; then
    echo "安装前端依赖..."
    npm install
fi

# 启动前端服务
echo -e "${GREEN}[Frontend] 启动服务 (Port 3000)...${NC}"
npm run dev &
FRONTEND_PID=$!

# 返回根目录
cd ..

echo -e "\n${GREEN}=== 所有服务已启动 ===${NC}"
echo -e "后端地址: http://localhost:8000"
echo -e "前端地址: http://localhost:3000"
echo -e "按 ${BLUE}Ctrl+C${NC} 停止所有服务"

# 等待所有后台进程
wait
