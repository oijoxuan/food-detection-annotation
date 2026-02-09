#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片数据分析脚本
扫描detect_food文件夹，分析图片数据并生成完整的分析报告
"""

import os
import json
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# 配置
BASE_DIR = Path(__file__).parent.parent  # detect_food 2目录
ANNOTATIONS_FILE = Path(__file__).parent / 'annotations_2026-02-05.json'
OUTPUT_FILE = Path(__file__).parent / 'analysis_data.json'

# 时间范围（自动扫描所有2026年的文件夹）
START_TIME = datetime.strptime('2026-01-16-16-50-04', '%Y-%m-%d-%H-%M-%S')
END_TIME = datetime.strptime('2026-02-02-19-34-02', '%Y-%m-%d-%H-%M-%S')

def parse_folder_time(folder_name):
    """解析文件夹时间戳"""
    try:
        # 格式: 2026-01-16-16-50-04-10
        parts = folder_name.split('-')
        if len(parts) >= 6:
            time_str = '-'.join(parts[:6])
            return datetime.strptime(time_str, '%Y-%m-%d-%H-%M-%S')
    except:
        pass
    return None

def is_in_time_range(folder_name):
    """检查文件夹是否在统计时间范围内"""
    folder_time = parse_folder_time(folder_name)
    if folder_time:
        return START_TIME <= folder_time <= END_TIME
    return False

def scan_images():
    """扫描所有图片文件"""
    images = {
        'original': [],  # 000027.jpg格式
        'segmented': {   # 000164_b0_shiguo.jpg格式
            'shiguo': {'b0': [], 'b1': [], 'b2': [], 'all': []},
            'feiniu': {'b0': [], 'b1': [], 'b2': [], 'all': []},
            'niangaoji': {'b0': [], 'b1': [], 'b2': [], 'all': []}
        }
    }
    
    # 遍历所有时间戳文件夹
    for folder in BASE_DIR.iterdir():
        if not folder.is_dir() or folder.name == 'analysis':
            continue
            
        # 检查时间范围
        if not is_in_time_range(folder.name):
            continue
            
        # 扫描文件夹中的jpg文件
        for img_file in folder.glob('*.jpg'):
            filename = img_file.name
            relative_path = f"{folder.name}/{filename}"
            
            # 判断是原始图片还是分割图片
            if re.match(r'^\d{6}\.jpg$', filename):
                # 原始图片格式: 000027.jpg
                images['original'].append(relative_path)
            elif '_b0_' in filename or '_b1_' in filename or '_b2_' in filename:
                # 分割图片格式: 000164_b0_shiguo.jpg
                segment_type = None
                if '_b0_' in filename:
                    segment_type = 'b0'
                elif '_b1_' in filename:
                    segment_type = 'b1'
                elif '_b2_' in filename:
                    segment_type = 'b2'
                
                if segment_type:
                    if 'shiguo' in filename:
                        images['segmented']['shiguo'][segment_type].append(relative_path)
                        images['segmented']['shiguo']['all'].append(relative_path)
                    elif 'feiniu' in filename:
                        images['segmented']['feiniu'][segment_type].append(relative_path)
                        images['segmented']['feiniu']['all'].append(relative_path)
                    elif 'niangaoji' in filename:
                        images['segmented']['niangaoji'][segment_type].append(relative_path)
                        images['segmented']['niangaoji']['all'].append(relative_path)
    
    return images

def load_annotations():
    """加载标注数据"""
    if not ANNOTATIONS_FILE.exists():
        print(f"警告: 标注文件不存在 {ANNOTATIONS_FILE}")
        return {}
    
    with open(ANNOTATIONS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def count_original_images_by_type(images, annotations):
    """统计每种菜品对应的原始图片数量"""
    # 收集每种菜品的图片编号
    food_image_numbers = {
        'shiguo': set(),
        'feiniu': set(),
        'niangaoji': set()
    }
    
    # 从分割图片中提取图片编号
    for food_type in ['shiguo', 'feiniu', 'niangaoji']:
        for img_path in images['segmented'][food_type]['all']:
            filename = img_path.split('/')[-1]
            match = re.match(r'^(\d{6})_', filename)
            if match:
                food_image_numbers[food_type].add(match.group(1))
    
    return {
        'shiguo': len(food_image_numbers['shiguo']),
        'feiniu': len(food_image_numbers['feiniu']),
        'niangaoji': len(food_image_numbers['niangaoji'])
    }

def analyze_passed_images(images, annotations):
    """分析通过检测的图片（未出现在标注中的图片）"""
    passed = {
        'shiguo': [],
        'feiniu': [],
        'niangaoji': []
    }
    
    annotated_set = set(annotations.keys())
    
    for food_type in ['shiguo', 'feiniu', 'niangaoji']:
        for img_path in images['segmented'][food_type]['all']:
            if img_path not in annotated_set:
                # 提取基本信息
                parts = img_path.split('/')
                folder = parts[0]
                filename = parts[1]
                
                # 提取图片编号
                match = re.match(r'^(\d{6})_b(\d)_(\w+)\.jpg$', filename)
                if match:
                    img_number = match.group(1)
                    segment_type = f"b{match.group(2)}"
                    food_name = match.group(3)
                    
                    # 原始图像路径
                    original_path = f"{folder}/{img_number}.jpg"
                    
                    # 菜品名称映射
                    food_name_cn = {
                        'shiguo': '石锅拌饭',
                        'feiniu': '肥牛锅',
                        'niangaoji': '年糕鸡'
                    }.get(food_name, food_name)
                    
                    passed[food_type].append({
                        'food_name': food_name_cn,
                        'filename': filename,
                        'original': original_path,
                        'segmented': img_path,
                        'result': 'pass'
                    })
    
    return passed

def analyze_issues(annotations):
    """分析问题项"""
    issues_by_type = {
        'shiguo': defaultdict(list),
        'feiniu': defaultdict(list),
        'niangaoji': defaultdict(list)
    }
    
    issue_names = {
        'incomplete': '图片不完整',
        'unclear': '图片不清晰',
        'misidentify': '误识别',
        'duplicate': '重复检测'
    }
    
    for img_path, issues in annotations.items():
        # 确定菜品类型
        food_type = None
        if 'shiguo' in img_path:
            food_type = 'shiguo'
        elif 'feiniu' in img_path:
            food_type = 'feiniu'
        elif 'niangaoji' in img_path:
            food_type = 'niangaoji'
        
        if not food_type:
            continue
        
        # 记录每个问题
        for issue in issues:
            issues_by_type[food_type][issue].append({
                'path': img_path,
                'issues': issues
            })
    
    return issues_by_type

def generate_analysis():
    """生成完整分析"""
    print("开始扫描图片...")
    images = scan_images()
    
    print("加载标注数据...")
    annotations = load_annotations()
    
    print("分析数据...")
    
    # 统计每种菜品的原始图片数量
    original_counts = count_original_images_by_type(images, annotations)
    
    # 基础统计
    stats = {
        'total_original': len(images['original']),
        'total_segmented': len(images['segmented']['shiguo']['all']) + len(images['segmented']['feiniu']['all']) + len(images['segmented']['niangaoji']['all']),
        'shiguo_original': original_counts['shiguo'],
        'shiguo_count': len(images['segmented']['shiguo']['all']),
        'shiguo_b0': len(images['segmented']['shiguo']['b0']),
        'shiguo_b1': len(images['segmented']['shiguo']['b1']),
        'shiguo_b2': len(images['segmented']['shiguo']['b2']),
        'feiniu_original': original_counts['feiniu'],
        'feiniu_count': len(images['segmented']['feiniu']['all']),
        'feiniu_b0': len(images['segmented']['feiniu']['b0']),
        'feiniu_b1': len(images['segmented']['feiniu']['b1']),
        'feiniu_b2': len(images['segmented']['feiniu']['b2']),
        'niangaoji_original': original_counts['niangaoji'],
        'niangaoji_count': len(images['segmented']['niangaoji']['all']),
        'niangaoji_b0': len(images['segmented']['niangaoji']['b0']),
        'niangaoji_b1': len(images['segmented']['niangaoji']['b1']),
        'niangaoji_b2': len(images['segmented']['niangaoji']['b2']),
    }
    
    # 通过检测的图片
    passed_images = analyze_passed_images(images, annotations)
    
    # 问题项分析
    issues_analysis = analyze_issues(annotations)
    
    # 汇总结果
    result = {
        'stats': stats,
        'passed_images': passed_images,
        'issues_analysis': issues_analysis,
        'all_images': images,
        'annotations': annotations,
        'time_range': {
            'start': START_TIME.strftime('%Y-%m-%d %H:%M:%S'),
            'end': END_TIME.strftime('%Y-%m-%d %H:%M:%S')
        }
    }
    
    # 保存结果
    print(f"保存分析结果到 {OUTPUT_FILE}")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    # 打印统计信息
    print("\n" + "="*50)
    print("分析完成！统计结果：")
    print("="*50)
    print(f"统计时间范围: {START_TIME.strftime('%Y-%m-%d %H:%M:%S')} 至 {END_TIME.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\n基础统计:")
    print(f"  采集图片张数: {stats['total_original']}")
    print(f"  石锅拌饭: {stats['shiguo_count']} 张")
    print(f"  肥牛锅: {stats['feiniu_count']} 张")
    print(f"  年糕鸡: {stats['niangaoji_count']} 张")
    
    print(f"\n通过检测（未标注问题）:")
    print(f"  石锅拌饭: {len(passed_images['shiguo'])} 张")
    print(f"  肥牛锅: {len(passed_images['feiniu'])} 张")
    print(f"  年糕鸡: {len(passed_images['niangaoji'])} 张")
    
    print(f"\n问题图片统计:")
    for food_type in ['shiguo', 'feiniu', 'niangaoji']:
        food_name = {'shiguo': '石锅拌饭', 'feiniu': '肥牛锅', 'niangaoji': '年糕鸡'}[food_type]
        print(f"  {food_name}:")
        for issue, items in issues_analysis[food_type].items():
            issue_name = {'incomplete': '图片不完整', 'unclear': '图片不清晰', 
                         'misidentify': '误识别', 'duplicate': '重复检测'}.get(issue, issue)
            print(f"    {issue_name}: {len(items)} 张")
    
    print("="*50)
    print(f"\n分析数据已保存到: {OUTPUT_FILE}")
    print("请在浏览器中打开 analysis.html 查看详细报告")

if __name__ == '__main__':
    generate_analysis()
