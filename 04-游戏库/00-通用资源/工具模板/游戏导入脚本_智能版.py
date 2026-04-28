#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏库智能导入脚本
支持多种Excel文件格式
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
    # 限制长度
    if len(name) > 100:
        name = name[:100]
    return name

def parse_game_content(content, file_type='体验式教育'):
    """解析游戏内容，提取结构化信息"""
    if not content or not isinstance(content, str):
        return {
            '游戏目标': '',
            '适合年龄': '',
            '参与人数': '',
            '建议时间': '',
            '所需物料': '',
            '游戏规则': '',
            '扩展玩法': '',
            '教学提示': '',
            '原始内容': content or ''
        }
    
    result = {
        '游戏目标': '',
        '适合年龄': '',
        '参与人数': '',
        '建议时间': '',
        '所需物料': '',
        '游戏规则': '',
        '扩展玩法': '',
        '教学提示': '',
        '原始内容': content
    }
    
    if file_type == '体验式教育':
        # 使用正则表达式提取基本信息
        # 游戏目标
        target_match = re.search(r'目标[：:]\s*(.+?)(?=\s*(年龄|人数|时间|准备工作|规则|$))', content)
        if target_match:
            result['游戏目标'] = target_match.group(1).strip()
        
        # 适合年龄
        age_match = re.search(r'年龄[：:]\s*(.+?)(?=\s*(人数|时间|准备工作|规则|$))', content)
        if age_match:
            result['适合年龄'] = age_match.group(1).strip()
        
        # 参与人数
        people_match = re.search(r'人数[：:]\s*(.+?)(?=\s*(时间|准备工作|规则|$))', content)
        if people_match:
            result['参与人数'] = people_match.group(1).strip()
        
        # 建议时间
        time_match = re.search(r'时间[：:]\s*(.+?)(?=\s*(准备工作|规则|$))', content)
        if time_match:
            result['建议时间'] = time_match.group(1).strip()
        
        # 所需物料
        material_match = re.search(r'准备工作[：:]\s*(.+?)(?=\s*(规则|$))', content)
        if material_match:
            result['所需物料'] = material_match.group(1).strip()
        
        # 尝试分割规则、扩展、提示
        # 查找规则部分
        rule_pattern = r'规则\s*([^延伸扩展提示]*?)(?=(延伸|扩展|提示|$))'
        rule_match = re.search(rule_pattern, content, re.DOTALL)
        if rule_match:
            rules = rule_match.group(1).strip()
            # 清理规则文本
            rules = rules.replace('■', '•').replace('●', '•')
            # 分割长段落
            rules = re.sub(r'•\s*', '\n• ', rules)
            result['游戏规则'] = rules
        
        # 查找扩展部分
        extend_pattern = r'(延伸|扩展)\s*([^提示]*?)(?=(提示|$))'
        extend_match = re.search(extend_pattern, content, re.DOTALL)
        if extend_match:
            extends = extend_match.group(2).strip()
            result['扩展玩法'] = extends
        
        # 查找提示部分
        tip_pattern = r'提示\s*(.*)'
        tip_match = re.search(tip_pattern, content, re.DOTALL)
        if tip_match:
            tips = tip_match.group(1).strip()
            tips = tips.replace('●', '•').replace('■', '•')
            tips = re.sub(r'•\s*', '\n• ', tips)
            result['教学提示'] = tips
    
    elif file_type == '自然游戏':
        # 自然游戏可能有不同的格式
        # 这里可以根据实际情况调整
        pass
    
    return result

def create_game_markdown(game_data, index, game_name, game_type, source_file):
    """创建游戏Markdown文件"""
    
    # 清理游戏名称
    safe_name = clean_filename(game_name)
    
    # 生成文件名
    filename = f"{index:02d}_{safe_name}.md"
    
    # 生成Markdown内容
    markdown = f"""# {game_name}

**编号**: {index} | **类型**: {game_type} | **来源**: {source_file}

## 基本信息
- **游戏目标**: {game_data.get('游戏目标', '')}
- **适合年龄**: {game_data.get('适合年龄', '')}
- **参与人数**: {game_data.get('参与人数', '')}
- **建议时间**: {game_data.get('建议时间', '')}
- **所需物料**: {game_data.get('所需物料', '')}

## 游戏规则
{game_data.get('游戏规则', '')}

## 扩展玩法
{game_data.get('扩展玩法', '')}

## 教学提示
{game_data.get('教学提示', '')}

## 完整内容
```
{game_data.get('原始内容', '')[:800]}
```

---
*导入自: {source_file}*
*文件: {filename}*
*处理时间: {datetime.now().strftime('%Y-%m-%d')}*
"""
    
    return filename, markdown

def process_excel_file(file_path, output_dir, game_type, file_format='auto'):
    """处理Excel文件"""
    print(f"处理文件: {file_path}")
    
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active
        
        games = []
        
        if game_type == '体验式教育':
            # 体验式教育格式
            for i, row in enumerate(ws.iter_rows(min_row=5, values_only=True), 5):
                if len(row) >= 4 and row[1] and row[2] and row[3]:
                    try:
                        index = int(row[1])
                        game_name = str(row[2]).strip()
                        game_content = str(row[3]).strip()
                        
                        if game_name and game_content:
                            games.append({
                                'index': index,
                                'name': game_name,
                                'content': game_content
                            })
                    except (ValueError, TypeError):
                        continue
        
        elif game_type == '自然游戏':
            # 自然游戏格式（从第3行开始）
            for i, row in enumerate(ws.iter_rows(min_row=3, values_only=True), 3):
                if len(row) >= 4 and row[1] and row[2] and row[3]:
                    try:
                        index = int(row[1])
                        game_name = str(row[2]).strip()
                        game_content = str(row[3]).strip()
                        
                        if game_name and game_content:
                            games.append({
                                'index': index,
                                'name': game_name,
                                'content': game_content
                            })
                    except (ValueError, TypeError):
                        continue
        
        elif game_type == '体适能游戏':
            # 体适能游戏格式（从第4行开始）
            for i, row in enumerate(ws.iter_rows(min_row=4, values_only=True), 4):
                if len(row) >= 5 and row[3] and row[4]:
                    try:
                        index = i - 3  # 从第4行开始，所以索引从1开始
                        game_name = str(row[3]).strip()
                        game_content = str(row[4]).strip()
                        
                        if game_name and game_content:
                            games.append({
                                'index': index,
                                'name': game_name,
                                'content': game_content
                            })
                    except (ValueError, TypeError):
                        continue
        
        else:
            # 通用处理：尝试自动检测
            print(f"警告: 未知的游戏类型 {game_type}，尝试通用处理")
            # 跳过表头，从第2行开始
            for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                # 寻找包含游戏名称和内容的列
                for j, cell in enumerate(row):
                    if cell and isinstance(cell, str) and len(cell.strip()) > 0:
                        # 简单判断：如果包含"游戏"或长度适中，可能是游戏名称
                        if '游戏' in cell or 2 <= len(cell.strip()) <= 50:
                            game_name = str(cell).strip()
                            # 下一列可能是内容
                            if j + 1 < len(row) and row[j + 1]:
                                game_content = str(row[j + 1]).strip()
                                games.append({
                                    'index': len(games) + 1,
                                    'name': game_name,
                                    'content': game_content
                                })
                            break
        
        print(f"找到 {len(games)} 个游戏")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 处理每个游戏
        processed_count = 0
        for game in games:
            game_data = parse_game_content(game['content'], game_type)
            
            filename, markdown = create_game_markdown(
                game_data, 
                game['index'],
                game['name'],
                game_type,
                os.path.basename(file_path)
            )
            
            output_path = os.path.join(output_dir, filename)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown)
            
            print(f"  ✓ 创建: {filename}")
            processed_count += 1
        
        return processed_count
        
    except Exception as e:
        print(f"处理文件时出错: {e}")
        import traceback
        traceback.print_exc()
        return 0

def update_game_index(new_games_count, game_type):
    """更新游戏库总索引"""
    index_file = "/Users/hanqing/Documents/Obsidian Vault/游戏库/游戏库总索引.md"
    
    if not os.path.exists(index_file):
        print(f"索引文件不存在: {index_file}")
        return
    
    try:
        with open(index_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 根据游戏类型更新状态
        status_map = {
            '体验式教育': '体验式教育经典游戏',
            '华德福游戏': '华德福经典游戏书',
            '体适能训练': '青少年体适能训练动作库',
            '体适能游戏': '体适能游戏',
            '智慧脚步游戏': '智慧的脚步游戏指南',
            '自然游戏': '自然游戏'
        }
        
        game_name = status_map.get(game_type, game_type)
        
        # 查找并更新状态
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if game_name in line and '|' in line:
                # 更新导入状态
                if '⏳ 待导入' in line:
                    lines[i] = line.replace('⏳ 待导入', f'✅ {new_games_count}个游戏完成')
                elif '✅' in line:
                    # 如果已经有完成标记，更新数量
                    import re
                    old_count = re.search(r'✅ (\d+)个', line)
                    if old_count:
                        old_num = int(old_count.group(1))
                        lines[i] = line.replace(f'✅ {old_num}个', f'✅ {new_games_count}个')
        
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
            f.write('\n'.join(lines))
        
        print(f"已更新游戏库总索引")
        
    except Exception as e:
        print(f"更新索引时出错: {e}")

def main():
    """主函数"""
    print("=== 游戏库智能导入脚本 ===\n")
    
    # 设置路径
    base_dir = "/Users/hanqing/Documents/Obsidian Vault/游戏库"
    excel_dir = os.path.join(base_dir, "Excel原始文件")
    output_base = os.path.join(base_dir, "Markdown游戏文件")
    
    # 定义要处理的文件
    files_to_process = [
        {
            'filename': '体验式教育经典游戏（60个）.xlsx',
            'game_type': '体验式教育',
            'output_subdir': '体验式教育'
        },
        {
            'filename': '自然游戏.xlsx',
            'game_type': '自然游戏',
            'output_subdir': '自然游戏'
        },
        {
            'filename': '体适能游戏6岁+.xlsx',
            'game_type': '体适能游戏',
            'output_subdir': '体适能游戏'
        }
    ]
    
    total_games = 0
    
    for file_info in files_to_process:
        file_path = os.path.join(excel_dir, file_info['filename'])
        
        if not os.path.exists(file_path):
            print(f"文件不存在: {file_path}")
            continue
        
        output_dir = os.path.join(output_base, file_info['output_subdir'])
        
        print(f"\n处理: {file_info['filename']}")
        print(f"类型: {file_info['game_type']}")
        print(f"输出目录: {output_dir}")
        
        count = process_excel_file(file_path, output_dir, file_info['game_type'])
        total_games += count
        
        if count > 0:
            update_game_index(count, file_info['game_type'])
        
        print(f"完成: {count} 个游戏")
    
    print(f"\n=== 导入完成 ===")
    print(f"总计导入: {total_games} 个游戏")

if __name__ == "__main__":
    main()