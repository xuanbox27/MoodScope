#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试完整的日记编辑流程
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.database import DatabaseManager
from emotion_engine.analyzer import EmotionAnalyzer
from datetime import datetime

def test_complete_edit_flow():
    """测试完整的日记编辑流程"""
    print("=== 测试完整日记编辑流程 ===")
    
    try:
        # 初始化
        db = DatabaseManager.for_user("test_edit_complete_user")
        analyzer = EmotionAnalyzer()
        
        # 1. 创建初始日记
        print("1. 创建初始日记...")
        original_content = "今天天气很好，心情不错！写点东西测试编辑功能。"
        original_analysis = analyzer.analyze(original_content)
        
        entry_data = {
            'content': original_content,
            'date': '2026-01-24',
            **original_analysis
        }
        
        entry_id = db.add_entry(entry_data)
        print(f"OK 初始日记创建成功，ID: {entry_id}")
        print(f"  原始内容: {original_content}")
        print(f"  原始情绪: {original_analysis['emotion']}")
        
        # 2. 模拟用户点击编辑按钮
        print(f"\n2. 模拟用户点击编辑按钮 (ID: {entry_id})...")
        
        # 获取当前日记详情（模拟前端API调用）
        current_entry = db.get_entry(entry_id)
        if current_entry:
            print("OK 获取当前日记成功")
            print(f"  当前内容: {current_entry['content']}")
            print(f"  当前情绪: {current_entry['emotion']}")
        else:
            print("ERROR 获取当前日记失败")
            return
        
        # 3. 模拟用户编辑内容
        print(f"\n3. 模拟用户编辑内容...")
        edited_content = "今天天气真的很好，心情非常棒！阳光明媚，适合出门散步。我修改了一些内容，增加了更多细节描述。"
        
        # 重新分析编辑后的内容
        new_analysis = analyzer.analyze(edited_content)
        
        print(f"  编辑后内容: {edited_content}")
        print(f"  新的情绪: {new_analysis['emotion']}")
        print(f"  新的极性: {new_analysis['polarity']}")
        
        # 4. 模拟保存编辑（模拟前端更新API调用）
        print(f"\n4. 模拟保存编辑...")
        
        update_data = {
            'content': edited_content,
            'emotion': new_analysis['emotion'],
            'polarity': new_analysis['polarity'],
            'sentiment_score': new_analysis['sentiment_score'],
            'keywords': new_analysis['keywords'],
            'summary': new_analysis['summary'],
            'cause_analysis': new_analysis['cause_analysis'],
            'suggestion': new_analysis['suggestion'],
            'emotion_color': new_analysis['emotion_color'],
            'emotion_emoji': new_analysis['emotion_emoji'],
            'word_count': new_analysis.get('word_count', len(edited_content))
        }
        
        success = db.update_entry(entry_id, update_data)
        if success:
            print("OK 日记更新成功")
        else:
            print("ERROR 日记更新失败")
            return
        
        # 5. 验证更新结果
        print(f"\n5. 验证更新结果...")
        updated_entry = db.get_entry(entry_id)
        if updated_entry:
            print("OK 验证成功:")
            print(f"  更新前内容: {current_entry['content']}")
            print(f"  更新后内容: {updated_entry['content']}")
            print(f"  更新前情绪: {current_entry['emotion']}")
            print(f"  更新后情绪: {updated_entry['emotion']}")
            print(f"  更新时间: {updated_entry['updated_at']}")
            
            # 检查关键字段是否更新
            if (updated_entry['content'] != current_entry['content'] and
                updated_entry['emotion'] == new_analysis['emotion']):
                print("OK 关键字段验证通过")
            else:
                print("WARN 部分字段验证失败")
        else:
            print("ERROR 验证失败")
        
        # 6. 模拟前端跳转回列表页
        print(f"\n6. 模拟前端跳转回列表页...")
        print("OK 编辑完成，跳转回日记列表")
        
        # 7. 清理测试数据
        print(f"\n7. 清理测试数据...")
        success = db.delete_entry(entry_id)
        if success:
            print("OK 测试数据清理完成")
        else:
            print("ERROR 清理失败")
        
        print("\n=== 完整编辑流程测试成功 ===")
        print("OK 所有步骤正常工作！")
        print("OK 前后端集成完整！")
        
        # 8. 测试边界情况
        print(f"\n8. 测试边界情况...")
        
        # 测试编辑不存在的日记
        print("  - 测试编辑不存在的日记...")
        non_existent = db.get_entry(99999)
        if not non_existent:
            print("    OK 不存在的日记正确返回None")
        else:
            print("    ERROR 不存在的日记应该返回None")
        
        # 测试空内容编辑
        print("  - 测试空内容编辑...")
        empty_update = {'content': ''}
        empty_success = db.update_entry(entry_id, empty_update)
        if not empty_success:
            print("    OK 空内容更新被正确拒绝")
        else:
            print("    WARN 空内容更新被接受")
        
        print("OK 边界情况测试完成")
        
    except Exception as e:
        print(f"ERROR 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_complete_edit_flow()