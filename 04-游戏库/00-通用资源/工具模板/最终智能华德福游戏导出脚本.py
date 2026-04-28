#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终智能华德福游戏导出脚本
智能处理年龄信息：优先使用章节中的具体年龄
"""

import os
import re
import pandas as pd
from datetime import datetime

def clean_text(text):
    """清理文本"""
    if pd.isna(text):
        return ""
    
    text = str(text).strip()
    if text == "" or text.lower() == "nan":
        return ""
    
    # 替换多个换行为单个换行
    text = re.sub(r'\n\s*\n+', '\n\n', text)
    return text

def clean_value(value, default="未指定"):
    """清理值"""
    if pd.isna(value):
        return default
    
    text = str(value).strip()
    if text == "" or text.lower() == "nan":
        return default
    
    return text

def get_suitable_age(age_group, chapter):
    """获取适宜年龄 - 智能逻辑"""
    # 清理值
    age_str = clean_value(age_group, "")
    chapter_str = clean_value(chapter, "")
    
    # 逻辑1：如果章节中有具体年龄（如7-8岁），优先使用
    if "岁" in chapter_str:
        # 尝试提取年龄模式
        age_match = re.search(r'(\d+[-~]?\d*岁)', chapter_str)
        if age_match:
            return age_match.group(1)
    
    # 逻辑2：如果年龄段有具体值，使用它
    if age_str != "" and age_str != "未指定":
        return age_str
    
    # 逻辑3：如果章节中有年龄关键词
    if "学龄前" in chapter_str:
        return "学龄前"
    elif "学龄后" in chapter_str:
        return "学龄后"
    elif "幼儿" in chapter_str:
        return "幼儿期"
    
    # 逻辑4：默认值
    return "未指定"

def extract_game_number(game_num):
    """从游戏编号中提取数字"""
    if pd.isna(game_num):
        return "000"
    
    text = str(game_num)
    match = re.search(r'(\d+)', text)
    if match:
        return match.group(1).zfill(3)
    return text.zfill(3)

def create_standard_markdown(game_data, index):
    """创建标准Markdown内容"""
    
    game_name = game_data['游戏名称']
    game_num = game_data['序号']
    age_group = game_data['年龄段']
    chapter = game_data['章节']
    category = game_data['游戏类别']
    
    # 获取适宜年龄
    suitable_age = get_suitable_age(age_group, chapter)
    
    # 构建标准模板内容
    content = f"""# {game_name}

**编号**: {extract_game_number(game_num)} | **类型**: 华德福游戏 | **来源**: 华德福经典游戏书

## 基本信息
- **游戏名称**: {game_name}
- **适宜年龄**: {suitable_age}
- **游戏人数**: 未指定
- **游戏时长**: 未指定
- **场地要求**: 未指定
- **游戏类型**: {category}
- **发展领域**: 未指定
- **华德福章节**: {chapter}
- **原始年龄段**: {age_group}

## 游戏说明
{clean_text(game_data.get('游戏说明/目的', ''))}

## 游戏目标
{clean_text(game_data.get('游戏说明/目的', ''))}

## 游戏准备
### 物料准备
{clean_text(game_data.get('场地/物料', ''))}

### 场地布置
{clean_text(game_data.get('操作布置图', ''))}

## 游戏玩法
### 游戏步骤
{clean_text(game_data.get('游戏玩法', ''))}

### 游戏规则
未指定

### 游戏变化
未指定

## 教学提示
*注：华德福教育强调游戏的自然性、节奏感和想象力发展*

## 安全注意事项
未指定

---
**导入时间**: {datetime.now().strftime('%Y-%m-%d')}  
**最后更新**: {datetime.now().strftime('%Y-%m-%d')}  
**数据行索引**: {index}
"""
    
    return content

def create_filename(game_name, game_num):
    """创建文件名"""
    # 清理游戏名称
    safe_name = re.sub(r'[<>:\"/\\|?*]', '', game_name)
    safe_name = safe_name.replace(' ', '_').replace('（', '_').replace('）', '_')
    safe_name = safe_name.replace('(', '_').replace(')', '_')
    
    num_str = extract_game_number(game_num)
    return f"W{num_str}_{safe_name}.md"

def export_waldorf_games():
    """导出华德福游戏"""
    print("=== 最终智能华德福游戏导出 ===")
    
    excel_path = "/Users/hanqing/Desktop/喂给ai的资料/华德福经典游戏书.xlsx"
    output_dir = "/Users/hanqing/Documents/Obsidian Vault/自然运动教研自动化体系/04-游戏库/Markdown游戏文件/华德福游戏"
    
    if not os.path.exists(excel_path):
        print(f"❌ 文件不存在: {excel_path}")
        return 0
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # 读取Excel文件，第4行为标题行
        df = pd.read_excel(excel_path, header=3)  # 0-based索引，header=3对应第4行
        
        print(f"数据形状: {df.shape}")
        print(f"列名: {list(df.columns)}")
        
        # 重命名列
        df.columns = [str(col).strip() for col in df.columns]
        
        # 处理每一行数据
        count = 0
        age_stats = {}
        
        for idx, row in df.iterrows():
            # 跳过空行
            game_name = row.get('游戏名称')
            if pd.isna(game_name) or str(game_name).strip() == '':
                continue
            
            game_data = {
                '游戏名称': clean_value(game_name),
                '年龄段': clean_value(row.get('年龄段', '')),
                '章节': clean_value(row.get('章节', '')),
                '游戏类别': clean_value(row.get('游戏类别', '未指定')),
                '序号': row.get('序号', idx + 1),
                '游戏说明/目的': row.get('游戏说明/目的', ''),
                '游戏玩法': row.get('游戏玩法', ''),
                '场地/物料': row.get('场地/物料', ''),
                '操作布置图': row.get('操作布置图', '')
            }
            
            # 获取适宜年龄
            suitable_age = get_suitable_age(game_data['年龄段'], game_data['章节'])
            age_stats[suitable_age] = age_stats.get(suitable_age, 0) + 1
            
            # 创建Markdown内容
            content = create_standard_markdown(game_data, idx + 5)  # idx+5对应Excel中的实际行号
            
            # 创建文件名
            filename = create_filename(game_data['游戏名称'], game_data['序号'])
            
            # 保存文件
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            count += 1
            if count <= 15:
                print(f"✓ {count:2d}. {filename} (年龄: {suitable_age})")
        
        print(f"\n✅ 华德福游戏导出完成，共导出 {count} 个游戏")
        
        # 统计年龄分布
        print("\n=== 年龄分布统计 ===")
        for age, num in sorted(age_stats.items()):
            print(f"  {age}: {num}个游戏")
        
        return count
        
    except Exception as e:
        print(f"❌ 导出失败: {e}")
        import traceback
        traceback.print_exc()
        return 0

def main():
    """主函数"""
    print("=== 最终智能华德福游戏导出脚本 ===")
    print("开始时间:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    count = export_waldorf_games()
    
    print("\n=== 导出完成 ===")
    print(f"导出游戏数: {count}个")
    print("完成时间:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

if __name__ == "__main__":
    main()
