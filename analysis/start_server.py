#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的HTTP服务器启动脚本
用于在本地查看分析报告和图片
"""

import http.server
import socketserver
import os
import webbrowser
from pathlib import Path

# 切换到项目根目录（detect_food文件夹）
PROJECT_ROOT = Path(__file__).parent.parent
os.chdir(PROJECT_ROOT)

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头，允许跨域访问
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()

    def log_message(self, format, *args):
        # 自定义日志格式
        print(f"[访问] {args[0]}")

def start_server():
    """启动HTTP服务器"""
    handler = MyHTTPRequestHandler
    
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print("="*60)
        print("📊 分析报告服务器已启动")
        print("="*60)
        print(f"\n当前工作目录: {os.getcwd()}")
        print(f"服务器地址: http://localhost:{PORT}")
        print(f"\n可访问的页面:")
        print(f"  - 主分析报告: http://localhost:{PORT}/analysis/analysis.html")
        print(f"  - 路径测试页: http://localhost:{PORT}/analysis/test_image_path.html")
        print(f"\n按 Ctrl+C 停止服务器")
        print("="*60 + "\n")
        
        # 自动在浏览器中打开分析报告
        try:
            webbrowser.open(f'http://localhost:{PORT}/analysis/analysis.html')
            print("✓ 已在浏览器中打开分析报告\n")
        except:
            print("⚠ 无法自动打开浏览器，请手动访问上述地址\n")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n服务器已停止")

if __name__ == '__main__':
    start_server()
