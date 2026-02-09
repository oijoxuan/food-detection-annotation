#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
食品检测数据扫描脚本
扫描所有文件夹，识别原始图片和分割图片，生成JSON数据文件
"""

import os
import json
import re
from pathlib import Path
from collections import defaultdict

def scan_folders(base_path):
    """扫描所有文件夹并提取图片信息"""
    data = []
    
    # 获取所有子文件夹
    folders = [f for f in os.listdir(base_path) 
               if os.path.isdir(os.path.join(base_path, f)) 
               and f.startswith('2026-')]
    
    folders.sort()
    print(f"找到 {len(folders)} 个文件夹")
    
    for folder in folders:
        folder_path = os.path.join(base_path, folder)
        folder_data = process_folder(folder_path, folder)
        data.extend(folder_data)
        print(f"处理文件夹: {folder}, 找到 {len(folder_data)} 条数据")
    
    return data

def process_folder(folder_path, folder_name):
    """处理单个文件夹"""
    items = []
    
    # 获取所有jpg文件
    jpg_files = [f for f in os.listdir(folder_path) if f.endswith('.jpg')]
    
    # 分组：找出原始图片和对应的分割图片
    # 原始图片格式: 000149.jpg
    # 分割图片格式: 000149_b0_shiguo.jpg, 000149_b1_feiniu.jpg 等
    
    image_groups = defaultdict(lambda: {'original': None, 'segmented': []})
    
    for jpg_file in jpg_files:
        # 检查是否为分割图片 (包含_b数字_)
        segmented_match = re.match(r'(\d+)_b(\d+)_(\w+)\.jpg', jpg_file)
        
        if segmented_match:
            # 这是分割图片
            image_id = segmented_match.group(1)
            b_index = segmented_match.group(2)
            dish_type = segmented_match.group(3)
            
            image_groups[image_id]['segmented'].append({
                'file': f"{folder_name}/{jpg_file}",
                'type': dish_type,
                'b_index': b_index
            })
        else:
            # 检查是否为原始图片 (纯数字.jpg)
            original_match = re.match(r'(\d+)\.jpg', jpg_file)
            if original_match:
                image_id = original_match.group(1)
                image_groups[image_id]['original'] = f"{folder_name}/{jpg_file}"
    
    # 构建数据结构
    for image_id, group in image_groups.items():
        # 只包含有分割图片的项
        if group['segmented']:
            # 按b_index排序
            group['segmented'].sort(key=lambda x: x['b_index'])
            
            items.append({
                'folder': folder_name,
                'imageId': image_id,
                'originalImage': group['original'] or f"{folder_name}/{image_id}.jpg",
                'segmentedImages': group['segmented']
            })
    
    # 按imageId排序
    items.sort(key=lambda x: x['imageId'])
    
    return items

def calculate_statistics(data):
    """计算统计信息"""
    stats = {
        'shiguo': 0,
        'feiniu': 0,
        'niangaoji': 0,
        'other': 0
    }
    
    for item in data:
        for seg in item['segmentedImages']:
            dish_type = seg['type']
            if dish_type in stats:
                stats[dish_type] += 1
            else:
                stats['other'] += 1
    
    return stats

def main():
    # 获取当前脚本所在目录
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    print("开始扫描文件夹...")
    data = scan_folders(base_path)
    
    print(f"\n总共找到 {len(data)} 条数据")
    
    # 计算统计
    stats = calculate_statistics(data)
    print("\n统计信息:")
    print(f"  石锅拌饭 (shiguo): {stats['shiguo']}")
    print(f"  肥牛锅 (feiniu): {stats['feiniu']}")
    print(f"  年糕鸡 (niangaoji): {stats['niangaoji']}")
    if stats['other'] > 0:
        print(f"  其他: {stats['other']}")
    
    # 保存为JSON文件
    output_file = os.path.join(base_path, 'data.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n数据已保存到: {output_file}")
    print("现在可以打开 annotation.html 进行标注了！")

if __name__ == '__main__':
    main()
