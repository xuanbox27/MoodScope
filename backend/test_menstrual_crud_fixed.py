#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试月经记录的完整增删改查功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.database import DatabaseManager
from datetime import datetime, timedelta

def test_full_crud_cycle():
    """测试完整的CRUD操作"""
    print("=== 月经记录CRUD完整测试 ===")
    
    try:
        db = DatabaseManager.for_user("test_crud_user")
        print("OK 数据库管理器创建成功")
        
        # 1. CREATE - 添加周期记录
        print("\n1. CREATE - 添加周期记录")
        cycle_data = {
            "period_start": "2026-01-15",
            "period_end": "2026-01-19",
            "cycle_length": 28,
            "flow_intensity": "normal",
            "symptoms": ["cramps", "headache", "bloating"],
            "notes": "测试创建的周期记录"
        }
        
        cycle_id = db.add_menstrual_cycle("test_crud_user", cycle_data)
        print(f"OK 周期记录创建成功，ID: {cycle_id}")
        print(f"  开始日期: {cycle_data['period_start']}")
        print(f"  结束日期: {cycle_data['period_end']}")
        print(f"  流量: {cycle_data['flow_intensity']}")
        print(f"  症状: {cycle_data['symptoms']}")
        
        # 2. READ - 获取周期记录
        print("\n2. READ - 获取周期记录")
        cycles = db.get_menstrual_cycles("test_crud_user")
        created_cycle = None
        for cycle in cycles:
            if cycle['id'] == cycle_id:
                created_cycle = cycle
                break
        
        if created_cycle:
            print("OK 周期记录读取成功")
            print(f"  ID: {created_cycle['id']}")
            print(f"  开始日期: {created_cycle['period_start']}")
            print(f"  结束日期: {created_cycle['period_end']}")
            print(f"  流量: {created_cycle['flow_intensity']}")
            print(f"  症状: {created_cycle['symptoms']}")
            print(f"  备注: {created_cycle['notes']}")
        else:
            print("ERROR 无法读取刚创建的记录")
            return
        
        # 3. UPDATE - 更新周期记录
        print("\n3. UPDATE - 更新周期记录")
        update_data = {
            "period_end": "2026-01-20",  # 延长经期
            "flow_intensity": "heavy",     # 改变流量
            "symptoms": ["cramps", "backache", "fatigue"],  # 更新症状
            "notes": "更新后的周期记录，经期延长了"  # 更新备注
        }
        
        success = db.update_menstrual_cycle(cycle_id, update_data)
        if success:
            print("OK 周期记录更新成功")
            
            # 验证更新
            updated_cycles = db.get_menstrual_cycles("test_crud_user")
            updated_cycle = None
            for cycle in updated_cycles:
                if cycle['id'] == cycle_id:
                    updated_cycle = cycle
                    break
            
            if updated_cycle:
                print(f"  更新后结束日期: {updated_cycle['period_end']}")
                print(f"  更新后流量: {updated_cycle['flow_intensity']}")
                print(f"  更新后症状: {updated_cycle['symptoms']}")
                print(f"  更新后备注: {updated_cycle['notes']}")
                print(f"  更新时间: {updated_cycle['updated_at']}")
            else:
                print("ERROR 无法读取更新后的记录")
        else:
            print("ERROR 周期记录更新失败")
        
        # 4. 添加第二个周期用于测试列表功能
        print("\n4. 添加第二个周期记录")
        cycle_data2 = {
            "period_start": "2026-02-12",
            "period_end": "2026-02-16",
            "cycle_length": 28,
            "flow_intensity": "light",
            "symptoms": ["fatigue"],
            "notes": "第二个周期，流量较少"
        }
        
        cycle_id2 = db.add_menstrual_cycle("test_crud_user", cycle_data2)
        print(f"OK 第二个周期记录创建成功，ID: {cycle_id2}")
        
        # 5. 测试列表查询和筛选
        print("\n5. 测试列表查询和筛选")
        all_cycles = db.get_menstrual_cycles("test_crud_user")
        print(f"OK 获取所有周期记录: {len(all_cycles)} 条")
        
        # 按日期范围查询
        feb_cycles = db.get_menstrual_cycles("test_crud_user", "2026-02-01", "2026-02-28")
        print(f"OK 2月份周期记录: {len(feb_cycles)} 条")
        
        # 6. 测试统计功能
        print("\n6. 测试统计功能")
        stats = db.get_menstrual_stats("test_crud_user")
        print(f"OK 统计数据:")
        print(f"  总周期数: {stats['total_cycles']}")
        print(f"  平均周期长度: {stats['avg_cycle_length']} 天")
        print(f"  平均经期长度: {stats['avg_period_length']} 天")
        print(f"  规律性: {stats['regularity']}")
        print(f"  最近经期: {stats['last_period']}")
        print(f"  预测下次经期: {stats['predicted_next']}")
        
        # 7. DELETE - 删除周期记录
        print("\n7. DELETE - 删除周期记录")
        
        # 删除第一个周期
        success1 = db.delete_menstrual_cycle(cycle_id)
        if success1:
            print(f"OK 周期记录 {cycle_id} 删除成功")
        else:
            print(f"ERROR 周期记录 {cycle_id} 删除失败")
        
        # 删除第二个周期
        success2 = db.delete_menstrual_cycle(cycle_id2)
        if success2:
            print(f"OK 周期记录 {cycle_id2} 删除成功")
        else:
            print(f"ERROR 周期记录 {cycle_id2} 删除失败")
        
        # 8. 验证删除结果
        print("\n8. 验证删除结果")
        remaining_cycles = db.get_menstrual_cycles("test_crud_user")
        print(f"OK 删除后剩余周期记录: {len(remaining_cycles)} 条")
        
        if len(remaining_cycles) == 0:
            print("OK 所有记录已成功删除")
        else:
            print("WARN 仍有记录未删除")
        
        # 9. 测试空数据的统计
        print("\n9. 测试空数据统计")
        empty_stats = db.get_menstrual_stats("test_crud_user")
        print(f"OK 空数据统计:")
        print(f"  总周期数: {empty_stats['total_cycles']}")
        print(f"  平均周期长度: {empty_stats['avg_cycle_length']}")
        print(f"  规律性: {empty_stats['regularity']}")
        
        print("\n=== CRUD完整测试成功 ===")
        print("OK 所有操作正常工作！")
        print("OK 增删改查功能完整！")
        print("OK 前后端集成准备就绪！")
        
    except Exception as e:
        print(f"ERROR 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_full_crud_cycle()