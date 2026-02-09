#!/bin/bash

# 图片数据分析系统 - 启动脚本

echo "======================================"
echo "图片数据分析系统"
echo "======================================"
echo ""

# 检查是否存在分析数据
if [ ! -f "analysis_data.json" ]; then
    echo "⚠️  未找到分析数据文件，正在生成..."
    echo ""
    python3 generate_analysis.py
    echo ""
fi

# 检查端口占用并选择可用端口
PORT=8000
while lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; do
    echo "⚠️  端口 $PORT 已被占用，尝试端口 $((PORT+1))..."
    PORT=$((PORT+1))
done

# 启动本地服务器
echo "🚀 启动本地服务器..."
echo ""
echo "请在浏览器中访问："
echo "👉 http://localhost:$PORT/index.html"
echo "👉 http://localhost:$PORT/analysis.html"
echo ""
echo "按 Ctrl+C 停止服务器"
echo "======================================"
echo ""

python3 -m http.server $PORT
