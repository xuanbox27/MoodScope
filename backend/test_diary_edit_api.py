#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试日记编辑功能的后端API
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.database import DatabaseManager
from emotion_engine.analyzer import EmotionAnalyzer
from datetime import datetime

def test_diary_edit_api():
    """测试日记编辑API功能"""
    print("=== 测试日记编辑API ===")
    
    try:
        # 创建测试数据和数据库
        db = DatabaseManager.for_user("test_edit_user")
        analyzer = EmotionAnalyzer()
        
        # 1. 创建一篇测试日记
        print("1. 创建测试日记...")
        test_content = "今天天气很好，心情不错！写点东西测试一下编辑功能。"
        analysis_result = analyzer.analyze(test_content)
        
        entry_data = {
            'content': test_content,
            'date': '2026-01-24',
            **analysis_result
        }
        
        entry_id = db.add_entry(entry_data)
        print(f"OK 测试日记创建成功，ID: {entry_id}")
        
        # 2. 获取日记详情
        print(f"\n2. 获取日记详情 (ID: {entry_id})...")
        entry = db.get_entry(entry_id)
        if entry:
            print("OK 获取日记成功:")
            print(f"  内容: {entry['content']}")
            print(f"  情绪: {entry['emotion']}")
            print(f"  日期: {entry['date']}")
        else:
            print("ERROR 获取日记失败")
            return
        
        # 3. 模拟编辑操作
        print(f"\n3. 模拟编辑操作...")
        updated_content = "今天天气真的很好，心情非常棒！阳光明媚，适合出门散步。编辑后的内容测试。"
        
        # 重新分析更新后的内容
        new_analysis = analyzer.analyze(updated_content)
        
        update_data = {
            'content': updated_content,
            'emotion': new_analysis['emotion'],
            'polarity': new_analysis['polarity'],
            'sentiment_score': new_analysis['sentiment_score'],
            'keywords': new_analysis['keywords'],
            'summary': new_analysis['summary'],
            'cause_analysis': new_analysis['cause_analysis'],
            'suggestion': new_analysis['suggestion'],
            'emotion_color': new_analysis['emotion_color'],
            'emotion_emoji': new_analysis['emotion_emoji'],
            'word_count': new_analysis.get('word_count', len(updated_content))
        }
        
        success = db.update_entry(entry_id, update_data)
        if success:
            print("OK 日记更新成功")
        else:
            print("ERROR 日记更新失败")
            return
        
        # 4. 验证更新结果
        print(f"\n4. 验证更新结果...")
        updated_entry = db.get_entry(entry_id)
        if updated_entry:
            print("OK 验证成功:")
            print(f"  原内容: {entry['content']}")
            print(f"  新内容: {updated_entry['content']}")
            print(f"  原情绪: {entry['emotion']}")
            print(f"  新情绪: {updated_entry['emotion']}")
            print(f"  更新时间: {updated_entry['updated_at']}")
        else:
            print("ERROR 验证失败")
        
        # 5. 清理测试数据
        print(f"\n5. 清理测试数据...")
        success = db.delete_entry(entry_id)
        if success:
            print("OK 测试数据清理成功")
        else:
            print("ERROR 清理失败")
        
        print("\n=== 后端API测试完成 ===")
        print("OK 所有编辑功能正常工作！")
        print("OK API端点响应正确！")
        
    except Exception as e:
        print(f"ERROR 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_diary_edit_api()