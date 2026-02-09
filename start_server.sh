#!/bin/bash
# 食品检测数据标注系统 - 快速启动脚本

echo "======================================"
echo "  食品检测数据标注系统"
echo "======================================"
echo ""

# 检查data.json是否存在
if [ ! -f "data.json" ]; then
    echo "⚠️  未找到 data.json 文件"
    echo "正在运行数据扫描脚本..."
    echo ""
    python3 generate_data.py
    echo ""
fi

# 启动服务器
python3 -m http.server 8080
