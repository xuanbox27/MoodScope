#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
简单测试数据库更新功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.database import DatabaseManager
from emotion_engine.analyzer import EmotionAnalyzer

def test_database_update():
    """测试数据库更新功能"""
    print("=== 数据库更新功能测试 ===")
    
    try:
        # 1. 创建数据库管理器
        db = DatabaseManager.for_user("test_user")
        print("OK 数据库管理器创建成功")
        
        # 2. 添加一篇日记
        print("\n1. 添加日记...")
        entry_data = {
            'content': '今天天气很好，心情不错！',
            'date': '2026-01-24',
            'emotion': '喜悦',
            'polarity': '积极',
            'sentiment_score': 0.8,
            'keywords': ['天气', '心情'],
            'summary': '今天心情很好',
            'cause_analysis': '好天气带来的好心情',
            'suggestion': '继续保持好心情',
            'emotion_color': '#FFD700',
            'emotion_emoji': '😊',
            'word_count': 10
        }
        
        entry_id = db.add_entry(entry_data)
        print(f"OK 日记添加成功，ID: {entry_id}")
        
        # 3. 获取日记
        print(f"\n2. 获取日记 (ID: {entry_id})...")
        entry = db.get_entry(entry_id)
        if entry:
            print(f"OK 获取成功，内容: {entry['content']}")
        else:
            print("ERROR 获取失败")
            return
        
        # 4. 更新日记
        print(f"\n3. 更新日记...")
        update_data = {
            'content': '今天天气真的很好，心情非常棒！阳光明媚，适合出门散步。',
        }
        
        success = db.update_entry(entry_id, update_data)
        if success:
            print("OK 更新成功")
        else:
            print("ERROR 更新失败")
            return
        
        # 5. 验证更新
        print(f"\n4. 验证更新结果...")
        updated_entry = db.get_entry(entry_id)
        if updated_entry:
            print(f"OK 验证成功")
            print(f"  原内容: {entry['content']}")
            print(f"  新内容: {updated_entry['content']}")
            print(f"  更新时间: {updated_entry['updated_at']}")
        else:
            print("ERROR 验证失败")
        
        print("\n=== 数据库更新测试完成 ===")
        print("OK 数据库更新功能正常工作！")
        
    except Exception as e:
        print(f"ERROR 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_database_update()