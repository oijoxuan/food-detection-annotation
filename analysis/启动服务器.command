#!/bin/bash
# 启动HTTP服务器查看分析报告
# 双击此文件即可启动

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
# 切换到项目根目录
cd "$SCRIPT_DIR/.."

echo "========================================"
echo "   图片数据分析报告 - 本地服务器"
echo "========================================"
echo ""
echo "正在启动服务器..."
echo "项目目录: $(pwd)"
echo ""

# 检查Python是否可用
if command -v python3 &> /dev/null; then
    # 使用Python3启动服务器
    python3 -m http.server 8000 --bind 127.0.0.1 &
    SERVER_PID=$!
    
    # 等待服务器启动
    sleep 2
    
    echo "✓ 服务器已启动！"
    echo ""
    echo "访问地址："
    echo "  http://localhost:8000/analysis/analysis.html"
    echo ""
    echo "提示："
    echo "  - 浏览器会自动打开分析报告"
    echo "  - 关闭此窗口将停止服务器"
    echo "  - 或按 Ctrl+C 停止服务器"
    echo ""
    echo "========================================"
    
    # 自动打开浏览器
    sleep 1
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        open "http://localhost:8000/analysis/analysis.html"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        xdg-open "http://localhost:8000/analysis/analysis.html" 2>/dev/null
    fi
    
    # 等待用户按Ctrl+C
    trap "echo ''; echo '正在停止服务器...'; kill $SERVER_PID 2>/dev/null; echo '服务器已停止'; exit 0" INT TERM
    
    wait $SERVER_PID
else
    echo "错误：未找到 Python3"
    echo "请先安装 Python 3"
    echo ""
    read -p "按任意键退出..."
    exit 1
fi
