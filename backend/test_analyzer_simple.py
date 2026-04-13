#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试分析器功能
"""

from emotion_engine.analyzer import EmotionAnalyzer

def test_analyzer():
    print("=== 测试情绪分析器 ===")
    
    # 初始化分析器
    analyzer = EmotionAnalyzer()
    print("OK 分析器初始化成功")
    
    # 测试用例
    test_cases = [
        "今天拿到了项目offer，感觉所有的努力都值得了！",
        "感觉压力很大，工作做不完，有点焦虑",
        "和朋友们一起吃饭聊天，真的很开心"
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\n--- 测试用例 {i} ---")
        print(f"输入: {text}")
        
        try:
            result = analyzer.analyze(text)
            
            print(f"情绪: {result.get('emotion', '未知')}")
            print(f"极性: {result.get('polarity', '未知')}")
            print(f"关键词: {result.get('keywords', [])}")
            
            # 检查是否有AI增强的内容
            if 'cause_analysis' in result:
                print(f"深度发现: {result['cause_analysis']}")
            
            if 'suggestion' in result:
                print(f"为你喝彩: {result['suggestion']}")
                
        except Exception as e:
            print(f"ERROR 分析失败: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_analyzer()