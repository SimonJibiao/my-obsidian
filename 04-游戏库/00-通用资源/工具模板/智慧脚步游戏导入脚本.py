#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智慧的脚步游戏指南导入脚本
处理特殊的矩阵式Excel结构
"""

import os
import re
import sys
from datetime import datetime
import openpyxl

def clean_filename(name):
    """清理文件名，移除非法字符"""
    if not name:
        return "未命名游戏"
    
    # 移除非法文件名字符
    illegal_chars = r'[<>:"/\\|?*]'
    name = re.sub(illegal_chars, '', str(name))
    # 移除首尾空格
    name = name.strip()
    # 移除换行符
    name = name.replace('\n', ' ').replace('\r', ' ')
    # 限制长度
    if len(name) > 100:
        name = name[:100]
    return name

def extract_game_info(game_text, game_number):
    """从游戏文本中提取游戏信息"""
    if not game_text:
        return {
            '游戏名称': f'游戏{game_number}',
            '游戏内容': '',
            '游戏目标': '',
            '适合年龄': '',
            '参与人数': '',
            '建议时间': ''
        }
    
    # 清理文本
    game_text = str(game_text).strip()
    
    # 提取游戏名称（通常以"游戏XX："开头）
    game_name = f'游戏{game_number}'
    name_match = re.search(r'游戏\d+[：:]\s*(.+?)(?=\n|$)', game_text)
    if name_match:
        game_name = name_match.group(1).strip()
    
    # 尝试提取基本信息
    result = {
        '游戏名称': game_name,
        '游戏内容': game_text,
        '游戏目标': '',
        '适合年龄': '',
        '参与人数': '',
        '建议时间': ''
    }
    
    # 这里可以根据实际内容添加更复杂的解析逻辑
    # 由于这个文件的结构特殊，可能需要手动处理或简化
    
    return result

def parse_wisdom_feet_excel(file_path):
    """解析智慧的脚步Excel文件"""
    print(f"解析文件: {file_path}")
    
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active
        
        games = []
        game_counter = 1
        
        # 从第8行开始是游戏数据
        for row_idx in range(8, ws.max_row + 1):
            row = list(ws.iter_rows(min_row=row_idx, max_row=row_idx, values_only=True))[0]
            
            # 获取主题信息
            kinesthetic_range = row[0]  # 动觉范围
            theme = row[1]              # 主题
            game_overview = row[2]      # 游戏概况
            main_game_name = row[3]     # 主要游戏名称
            
            # 如果这一行有主题信息，记录当前主题
            if theme:
                current_theme = theme
                current_kinesthetic = kinesthetic_range if kinesthetic_range else ""
                current_overview = game_overview if game_overview else ""
                current_main_game = main_game_name if main_game_name else ""
            
            # 处理第8-10列的游戏（对应不同的年龄段）
            # 列索引：7->列H, 8->列I, 9->列J (0-based索引)
            age_columns = {
                7: '20月-3岁半',  # 列H
                8: '3-4岁',       # 列I
                9: '4岁以后'      # 列J
            }
            
            for col_idx, age_range in age_columns.items():
                if col_idx < len(row) and row[col_idx]:
                    game_text = row[col_idx]
                    
                    # 提取游戏信息
                    game_info = extract_game_info(game_text, game_counter)
                    
                    # 添加主题信息
                    game_info['动觉范围'] = current_kinesthetic
                    game_info['主题'] = current_theme
                    game_info['游戏概况'] = current_overview
                    game_info['主要游戏名称'] = current_main_game
                    game_info['适合年龄'] = age_range
                    game_info['游戏编号'] = game_counter
                    
                    games.append(game_info)
                    game_counter += 1
        
        print(f"找到 {len(games)} 个游戏")
        return games
        
    except Exception as e:
        print(f"解析文件时出错: {e}")
        import traceback
        traceback.print_exc()
        return []

def create_wisdom_feet_markdown(game_info, output_dir):
    """创建智慧的脚步游戏Markdown文件"""
    
    # 清理游戏名称
    safe_name = clean_filename(game_info['游戏名称'])
    
    # 生成文件名
    filename = f"{game_info['游戏编号']:03d}_{safe_name}.md"
    
    # 生成Markdown内容
    markdown = f"""# {game_info['游戏名称']}

**编号**: {game_info['游戏编号']} | **类型**: 智慧脚步游戏 | **来源**: 智慧的脚步游戏指南

## 主题信息
- **动觉范围**: {game_info.get('动觉范围', '')}
- **主题**: {game_info.get('主题', '')}
- **主要游戏**: {game_info.get('主要游戏名称', '')}
- **游戏概况**: {game_info.get('游戏概况', '')}

## 基本信息
- **适合年龄**: {game_info.get('适合年龄', '')}
- **游戏目标**: {game_info.get('游戏目标', '')}
- **参与人数**: {game_info.get('参与人数', '')}
- **建议时间**: {game_info.get('建议时间', '')}

## 游戏内容
{game_info.get('游戏内容', '')}

## 教学提示
*根据游戏内容进行适当引导和调整*

## 扩展玩法
*可结合其他游戏进行延伸和拓展*

---
*导入自: 智慧的脚步游戏指南（450个游戏）.xlsx*
*文件: {filename}*
*处理时间: {datetime.now().strftime('%Y-%m-%d')}*
"""
    
    output_path = os.path.join(output_dir, filename)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown)
    
    return filename

def main():
    """主函数"""
    print("=== 智慧的脚步游戏指南导入脚本 ===\n")
    
    # 设置路径
    base_dir = "/Users/hanqing/Documents/Obsidian Vault/游戏库"
    excel_dir = os.path.join(base_dir, "Excel原始文件")
    output_dir = os.path.join(base_dir, "Markdown游戏文件", "智慧脚步游戏")
    
    # 处理文件
    file_path = os.path.join(excel_dir, "智慧的脚步游戏指南（450个游戏）.xlsx")
    
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return
    
    # 解析Excel文件
    games = parse_wisdom_feet_excel(file_path)
    
    if not games:
        print("未找到游戏数据")
        return
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 处理每个游戏
    processed_count = 0
    for game_info in games:
        filename = create_wisdom_feet_markdown(game_info, output_dir)
        print(f"  ✓ 创建: {filename}")
        processed_count += 1
        
        # 每处理10个游戏输出一次进度
        if processed_count % 10 == 0:
            print(f"  进度: {processed_count}/{len(games)}")
    
    print(f"\n=== 导入完成 ===")
    print(f"总计导入: {processed_count} 个游戏")
    
    # 更新游戏库总索引
    update_game_index(processed_count)

def update_game_index(new_games_count):
    """更新游戏库总索引"""
    index_file = "/Users/hanqing/Documents/Obsidian Vault/游戏库/游戏库总索引.md"
    
    if not os.path.exists(index_file):
        print(f"索引文件不存在: {index_file}")
        return
    
    try:
        import re
        
        with open(index_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新智慧的脚步游戏指南状态
        old_status = "智慧的脚步游戏指南 | 智慧的脚步游戏指南（450个游戏）.xlsx | 450 | ⏳ 待导入 |"
        new_status = f"智慧的脚步游戏指南 | 智慧的脚步游戏指南（450个游戏）.xlsx | 450 | ✅ {new_games_count}个游戏完成 |"
        content = content.replace(old_status, new_status)
        
        # 更新总统计
        total_match = re.search(r'\*\*已导入\*\*: (\d+)个', content)
        if total_match:
            old_total = int(total_match.group(1))
            new_total = old_total + new_games_count
            content = re.sub(r'\*\*已导入\*\*: \d+个', f'**已导入**: {new_total}个', content)
        
        # 更新待导入数
        pending_match = re.search(r'\*\*待导入\*\*: (\d+)\+个', content)
        if pending_match:
            old_pending = int(pending_match.group(1))
            new_pending = max(0, old_pending - new_games_count)
            content = re.sub(r'\*\*待导入\*\*: \d+\+个', f'**待导入**: {new_pending}+个', content)
        
        # 更新最后更新日期
        today = datetime.now().strftime('%Y-%m-%d')
        content = re.sub(r'\*\*最后更新\*\*: \d{4}-\d{2}-\d{2}', f'**最后更新**: {today}', content)
        
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"已更新游戏库总索引")
        
    except Exception as e:
        print(f"更新索引时出错: {e}")

if __name__ == "__main__":
    main()