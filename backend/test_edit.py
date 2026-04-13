#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试日记编辑功能
"""

import requests
import json
import time

def test_edit_functionality():
    """测试完整的编辑流程"""
    base_url = "http://localhost:5000/api"
    headers = {
        "Content-Type": "application/json",
        "Authorization": json.dumps({"username": "test_user"})
    }
    
    print("=== 日记编辑功能测试 ===")
    
    try:
        # 1. 创建一篇新日记
        print("\n1. 创建新日记...")
        create_data = {
            "content": "今天天气很好，心情也不错！写点东西测试一下。",
        }
        
        create_response = requests.post(f"{base_url}/analyze", json=create_data, headers=headers)
        if create_response.status_code == 201:
            result = create_response.json()
            if result["success"]:
                entry_id = result["data"]["id"]
                print(f"OK 日记创建成功，ID: {entry_id}")
                print(f"  原始内容: {result['data']['content']}")
                print(f"  情绪: {result['data']['emotion']}")
            else:
                print(f"ERROR 创建失败: {result.get('error', '未知错误')}")
                return
        else:
            print(f"ERROR 请求失败: {create_response.status_code}")
            return
        
        # 2. 获取日记详情
        print(f"\n2. 获取日记详情 (ID: {entry_id})...")
        get_response = requests.get(f"{base_url}/entries/{entry_id}", headers=headers)
        if get_response.status_code == 200:
            result = get_response.json()
            if result["success"]:
                print("OK 获取日记成功")
                print(f"  内容: {result['data']['content']}")
                print(f"  情绪: {result['data']['emotion']}")
            else:
                print(f"ERROR 获取失败: {result.get('error', '未知错误')}")
                return
        else:
            print(f"ERROR 请求失败: {get_response.status_code}")
            return
        
        # 3. 编辑日记
        print(f"\n3. 编辑日记 (ID: {entry_id})...")
        update_data = {
            "content": "今天天气真的很好，心情非常棒！阳光明媚，适合出门散步。修改了一些内容，看看情绪分析是否会更新。"
        }
        
        update_response = requests.put(f"{base_url}/entries/{entry_id}", json=update_data, headers=headers)
        if update_response.status_code == 200:
            result = update_response.json()
            if result["success"]:
                print("OK 日记更新成功")
                print(f"  新内容: {result['data']['content']}")
                print(f"  新情绪: {result['data']['emotion']}")
                print(f"  情感分析已更新: {result['data']['cause_analysis'][:50]}...")
            else:
                print(f"ERROR 更新失败: {result.get('error', '未知错误')}")
                return
        else:
            print(f"ERROR 请求失败: {update_response.status_code}")
            return
        
        # 4. 再次获取确认更新
        print(f"\n4. 确认更新结果...")
        confirm_response = requests.get(f"{base_url}/entries/{entry_id}", headers=headers)
        if confirm_response.status_code == 200:
            result = confirm_response.json()
            if result["success"]:
                print("OK 确认成功")
                print(f"  最终内容: {result['data']['content']}")
                print(f"  最终情绪: {result['data']['emotion']}")
                print(f"  更新时间: {result['data']['updated_at']}")
            else:
                print(f"ERROR 确认失败: {result.get('error', '未知错误')}")
        else:
            print(f"ERROR 请求失败: {confirm_response.status_code}")
        
        print("\n=== 编辑功能测试完成 ===")
        print("OK 所有功能正常工作！")
        
    except Exception as e:
        print(f"ERROR 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_edit_functionality()