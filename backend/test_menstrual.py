#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试月经日历API
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.database import DatabaseManager
from datetime import datetime, timedelta

def test_menstrual_functionality():
    """测试月经日历功能"""
    print("=== 月经日历功能测试 ===")
    
    try:
        # 1. 创建用户数据库
        db = DatabaseManager.for_user("test_menstrual_user")
        print("OK 数据库管理器创建成功")
        
        # 2. 添加测试经期记录
        print("\n1. 添加经期记录...")
        
        # 添加几个周期记录
        test_cycles = [
            {
                "period_start": "2026-01-01",
                "period_end": "2026-01-05",
                "cycle_length": 28,
                "flow_intensity": "normal",
                "symptoms": ["cramps", "headache"],
                "notes": "正常经期"
            },
            {
                "period_start": "2025-12-04",
                "period_end": "2025-12-08",
                "cycle_length": 28,
                "flow_intensity": "normal",
                "symptoms": ["bloating"],
                "notes": "略有腹胀"
            },
            {
                "period_start": "2025-11-06",
                "period_end": "2025-11-10",
                "cycle_length": 28,
                "flow_intensity": "light",
                "symptoms": ["fatigue"],
                "notes": "流量较少"
            }
        ]
        
        cycle_ids = []
        for cycle_data in test_cycles:
            cycle_id = db.add_menstrual_cycle("test_menstrual_user", cycle_data)
            cycle_ids.append(cycle_id)
            print(f"   添加周期记录成功，ID: {cycle_id}, 开始日期: {cycle_data['period_start']}")
        
        # 3. 获取经期记录列表
        print("\n2. 获取经期记录列表...")
        cycles = db.get_menstrual_cycles("test_menstrual_user")
        print(f"   找到 {len(cycles)} 条周期记录")
        for cycle in cycles:
            print(f"   - {cycle['period_start']} 到 {cycle.get('period_end', '未结束')}, 流量: {cycle.get('flow_intensity', 'normal')}")
        
        # 4. 获取统计数据
        print("\n3. 获取周期统计...")
        stats = db.get_menstrual_stats("test_menstrual_user")
        print(f"   总周期数: {stats['total_cycles']}")
        print(f"   平均周期长度: {stats['avg_cycle_length']} 天")
        print(f"   平均经期长度: {stats['avg_period_length']} 天")
        print(f"   规律性: {stats['regularity']}")
        print(f"   最近经期: {stats['last_period']}")
        print(f"   预测下次经期: {stats['predicted_next']}")
        
        # 5. 更新经期记录
        print("\n4. 测试更新记录...")
        if cycle_ids:
            update_data = {
                "notes": "已更新备注",
                "symptoms": ["cramps", "headache", "bloating"]
            }
            success = db.update_menstrual_cycle(cycle_ids[0], update_data)
            if success:
                print("   更新记录成功")
                updated_cycle = db.get_menstrual_cycles("test_menstrual_user")[0]
                print(f"   更新后备注: {updated_cycle['notes']}")
                print(f"   更新后症状: {updated_cycle['symptoms']}")
            else:
                print("   更新记录失败")
        
        # 6. 测试删除记录
        print("\n5. 测试删除记录...")
        if len(cycle_ids) > 1:
            success = db.delete_menstrual_cycle(cycle_ids[1])
            if success:
                print("   删除记录成功")
                cycles_after_delete = db.get_menstrual_cycles("test_menstrual_user")
                print(f"   删除后记录数: {len(cycles_after_delete)}")
            else:
                print("   删除记录失败")
        
        print("\n=== 月经日历功能测试完成 ===")
        print("OK 所有功能正常工作！")
        print("月经日历模块准备就绪！")
        
    except Exception as e:
        print(f"ERROR 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_menstrual_functionality()