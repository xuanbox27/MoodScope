"""
情绪分析引擎单元测试
测试analyzer.py和keyword_dict.py中的核心功能
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from emotion_engine.analyzer import EmotionAnalyzer, EmotionType, analyze_emotion
from emotion_engine.keyword_dict import (
    EmotionKeywordDictionary, 
    EmotionCategory,
    POSITIVE_EMOTIONS,
    NEGATIVE_EMOTIONS,
    NEUTRAL_EMOTIONS,
    get_dictionary
)


class TestEmotionAnalyzer(unittest.TestCase):
    """测试EmotionAnalyzer类"""
    
    def setUp(self):
        self.analyzer = EmotionAnalyzer()
    
    def test_positive_sentiment_structure(self):
        """测试积极情绪文本结构"""
        text = "今天项目汇报很顺利，团队合作愉快！晚上跑了5公里，感觉整个人都轻松了。"
        result = self.analyzer.analyze(text)
        
        self.assertIn('polarity', result)
        self.assertIn('sentiment_score', result)
        self.assertIn('emotion', result)
        self.assertIn('emotion_emoji', result)
        self.assertIn('emotion_color', result)
        self.assertIn('keywords', result)
        self.assertIn('cause_analysis', result)
        self.assertIn('suggestion', result)
    
    def test_negative_sentiment_structure(self):
        """测试消极情绪文本结构"""
        text = "今天工作压力很大，deadline临近，感觉很焦虑。"
        result = self.analyzer.analyze(text)
        
        self.assertIn('polarity', result)
        self.assertIn('sentiment_score', result)
        self.assertIn('emotion', result)
        self.assertIsInstance(result['keywords'], list)
    
    def test_neutral_sentiment(self):
        """测试中性情绪文本"""
        text = "今天就是很普通的一天，没什么特别的。"
        result = self.analyzer.analyze(text)
        
        self.assertIn('emotion', result)
        self.assertIn('polarity', result)
    
    def test_empty_text(self):
        """测试空文本"""
        result = self.analyzer.analyze("")
        
        self.assertEqual(result['emotion'], '平静')
        self.assertEqual(result['polarity'], 0)
        self.assertEqual(result['suggestion'], '请输入你的日记内容')
    
    def test_whitespace_only(self):
        """测试只有空白字符"""
        result = self.analyzer.analyze("   ")
        
        self.assertEqual(result['emotion'], '平静')
        self.assertEqual(result['word_count'], 0)
    
    def test_keyword_extraction(self):
        """测试关键词提取"""
        text = "今天项目汇报很顺利，团队合作愉快"
        result = self.analyzer.analyze(text)
        
        self.assertIsInstance(result['keywords'], list)
        for keyword in result['keywords']:
            self.assertIsInstance(keyword, str)
    
    def test_summary_generation(self):
        """测试摘要生成"""
        text = "今天项目汇报很顺利，团队合作愉快！晚上跑了5公里，感觉整个人都轻松了。"
        result = self.analyzer.analyze(text)
        
        self.assertIsInstance(result['summary'], str)
        self.assertTrue(len(result['summary']) > 0)
    
    def test_cause_analysis_content(self):
        """测试归因分析内容"""
        texts = [
            "今天工作压力很大",
            "和家人一起吃饭",
            "今天就是很普通的一天"
        ]
        
        for text in texts:
            result = self.analyzer.analyze(text)
            self.assertIsInstance(result['cause_analysis'], str)
            self.assertTrue(len(result['cause_analysis']) > 0)
    
    def test_suggestion_content(self):
        """测试建议内容"""
        texts = [
            "今天项目汇报很顺利",
            "今天工作压力很大",
            "今天就是很普通的一天",
            "和家人一起吃饭聊天"
        ]
        
        for text in texts:
            result = self.analyzer.analyze(text)
            self.assertIsInstance(result['suggestion'], str)
            self.assertTrue(len(result['suggestion']) > 0)
    
    def test_polarity_values(self):
        """测试极性值范围"""
        self.assertEqual(self.analyzer._sentiment_to_polarity(0.8), 1)
        self.assertEqual(self.analyzer._sentiment_to_polarity(0.5), 0)
        self.assertEqual(self.analyzer._sentiment_to_polarity(0.2), -1)
    
    def test_sentiment_intensity_values(self):
        """测试情感强度值"""
        self.assertEqual(self.analyzer._get_sentiment_intensity(0.9), "very_strong")
        self.assertEqual(self.analyzer._get_sentiment_intensity(0.7), "strong")
        self.assertEqual(self.analyzer._get_sentiment_intensity(0.5), "moderate")
        self.assertEqual(self.analyzer._get_sentiment_intensity(0.3), "weak")
        self.assertEqual(self.analyzer._get_sentiment_intensity(0.1), "very_weak")
    
    def test_emotion_colors_exist(self):
        """测试情绪颜色存在且有效"""
        expected_colors = {
            EmotionType.JOY: "#22C55E",
            EmotionType.CALM: "#808080",
            EmotionType.ANXIETY: "#EF4444",
            EmotionType.SAD: "#3B82F6",
            EmotionType.ANGRY: "#F97316",
            EmotionType.TIRED: "#A855F7",
            EmotionType.GRATEFUL: "#EC4899",
            EmotionType.EXCITED: "#EAB308"
        }
        
        for emotion, expected_color in expected_colors.items():
            result = self.analyzer.analyze(emotion.value)
            self.assertIn('emotion_color', result)
            self.assertTrue(result['emotion_color'].startswith('#'))
    
    def test_emotion_emojis_exist(self):
        """测试情绪emoji存在且有效"""
        expected_emojis = {
            EmotionType.JOY: "☀️",
            EmotionType.CALM: "⛅",
            EmotionType.ANXIETY: "🌧️",
            EmotionType.SAD: "🌧️",
            EmotionType.ANGRY: "⚡",
            EmotionType.TIRED: "💤",
            EmotionType.GRATEFUL: "💖",
            EmotionType.EXCITED: "🎉"
        }
        
        for emotion, expected_emoji in expected_emojis.items():
            result = self.analyzer.analyze(emotion.value)
            self.assertIn('emotion_emoji', result)
            self.assertIsInstance(result['emotion_emoji'], str)
    
    def test_batch_analyze(self):
        """测试批量分析"""
        texts = [
            "今天心情很好！",
            "今天很不开心",
            "今天一般般"
        ]
        
        results = self.analyzer.batch_analyze(texts)
        
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertIn('emotion', result)
            self.assertIn('sentiment_score', result)
            self.assertIn('polarity', result)
    
    def test_get_emotion_trends(self):
        """测试情绪趋势统计"""
        texts = [
            "今天心情很好！",
            "今天心情很好！",
            "今天很不开心",
            "今天一般般",
            "今天一般般"
        ]
        
        results = self.analyzer.batch_analyze(texts)
        trends = self.analyzer.get_emotion_trends(results)
        
        self.assertEqual(trends['total_entries'], 5)
        self.assertIn('emotion_distribution', trends)
        self.assertIn('average_sentiment', trends)
        self.assertIn('dominant_emotion', trends)
        self.assertIn('top_keywords', trends)
    
    def test_convenience_function(self):
        """测试便捷函数"""
        result = analyze_emotion("今天天气很好！")
        
        self.assertIn('emotion', result)
        self.assertIn('sentiment_score', result)
        self.assertIn('polarity', result)
    
    def test_configurable_thresholds(self):
        """测试可配置的阈值"""
        custom_analyzer = EmotionAnalyzer({
            'sentiment_threshold_positive': 0.7,
            'sentiment_threshold_negative': 0.3
        })
        
        result = custom_analyzer.analyze("今天项目汇报很顺利")
        self.assertIn('polarity', result)
    
    def test_word_count(self):
        """测试词数统计"""
        text = "今天心情很好！"
        result = self.analyzer.analyze(text)
        
        self.assertGreater(result['word_count'], 0)
        self.assertEqual(result['word_count'], len(text))
    
    def test_result_structure_complete(self):
        """测试结果结构完整性"""
        text = "今天项目汇报很顺利，团队合作愉快！"
        result = self.analyzer.analyze(text)
        
        required_fields = [
            'emotion', 'emotion_enum', 'polarity', 'sentiment_score',
            'sentiment_intensity', 'keywords', 'summary', 'cause_analysis',
            'suggestion', 'word_count', 'emotion_color', 'emotion_emoji'
        ]
        
        for field in required_fields:
            self.assertIn(field, result, f"缺少必要字段: {field}")
    
    def test_sentiment_score_range(self):
        """测试情感分数范围"""
        text = "今天心情很好！"
        result = self.analyzer.analyze(text)
        
        self.assertGreaterEqual(result['sentiment_score'], 0)
        self.assertLessEqual(result['sentiment_score'], 1)
    
    def test_emotion_enum_values(self):
        """测试情绪枚举值"""
        emotions = ["喜悦", "平静", "焦虑", "低落", "愤怒", "疲惫", "感恩", "期待"]
        
        for emotion in emotions:
            result = self.analyzer.analyze(emotion)
            self.assertIn('emotion', result)


class TestEmotionKeywordDictionary(unittest.TestCase):
    """测试EmotionKeywordDictionary类"""
    
    def setUp(self):
        self.dictionary = EmotionKeywordDictionary()
    
    def test_positive_emotions_valid(self):
        """测试正面情绪词有效"""
        for word in POSITIVE_EMOTIONS:
            self.assertIsInstance(word, str)
            self.assertTrue(len(word) > 0)
    
    def test_negative_emotions_valid(self):
        """测试负面情绪词有效"""
        for word in NEGATIVE_EMOTIONS:
            self.assertIsInstance(word, str)
            self.assertTrue(len(word) > 0)
    
    def test_neutral_emotions_valid(self):
        """测试中性情绪词有效"""
        for word in NEUTRAL_EMOTIONS:
            self.assertIsInstance(word, str)
            self.assertTrue(len(word) > 0)
    
    def test_count_emotion_words(self):
        """测试情绪词统计"""
        text = "今天很开心，但是有时候也会感到难过。"
        counts = self.dictionary.count_emotion_words(text)
        
        self.assertIn(EmotionCategory.POSITIVE, counts)
        self.assertIn(EmotionCategory.NEGATIVE, counts)
    
    def test_intensity_detection_has_value(self):
        """测试强度检测有返回值"""
        result = self.dictionary.get_intensity("今天非常开心")
        self.assertIsNotNone(result)
        self.assertTrue(hasattr(result, 'value'))
    
    def test_negation_detection(self):
        """测试否定检测"""
        self.assertTrue(
            self.dictionary.is_negated("今天不开心", "开心")
        )
        self.assertFalse(
            self.dictionary.is_negated("今天很开心", "开心")
        )
    
    def test_context_keywords_extraction_has_work(self):
        """测试上下文关键词提取包含工作"""
        text = "今天工作压力很大，晚上去跑步放松一下。"
        context = self.dictionary.extract_context_keywords(text)
        
        self.assertIn('工作', context)
        self.assertTrue(len(context['工作']) > 0)
    
    def test_context_keywords_extraction_has_exercise(self):
        """测试上下文关键词提取包含运动"""
        text = "今天工作压力很大，晚上去跑步放松一下。"
        context = self.dictionary.extract_context_keywords(text)
        
        has_exercise = any(
            '运动' in category or '跑步' in keywords 
            for category, keywords in context.items()
        )
        self.assertTrue(has_exercise)
    
    def test_suggestion_keywords(self):
        """测试建议关键词"""
        for emotion in ['喜悦', '平静', '焦虑', '低落']:
            keywords = self.dictionary.get_suggestion_keyword(emotion)
            self.assertIsInstance(keywords, list)
            self.assertTrue(len(keywords) > 0)
    
    def test_all_emotions_is_set(self):
        """测试ALL_EMOTIONS是集合"""
        all_emotions = self.dictionary.ALL_EMOTIONS
        
        self.assertIsInstance(all_emotions, set)
        self.assertGreater(len(all_emotions), 0)
    
    def test_get_dictionary_function(self):
        """测试获取词典实例函数"""
        dict1 = get_dictionary()
        dict2 = get_dictionary()
        
        self.assertIsInstance(dict1, EmotionKeywordDictionary)
        self.assertIsNot(dict1, dict2)
    
    def test_instance_has_all_properties(self):
        """测试实例有所有属性"""
        self.assertTrue(hasattr(self.dictionary, 'POSITIVE_EMOTIONS'))
        self.assertTrue(hasattr(self.dictionary, 'NEGATIVE_EMOTIONS'))
        self.assertTrue(hasattr(self.dictionary, 'NEUTRAL_EMOTIONS'))
        self.assertTrue(hasattr(self.dictionary, 'ALL_EMOTIONS'))


class TestPromptTemplates(unittest.TestCase):
    """测试Prompt模板"""
    
    def setUp(self):
        from emotion_engine.prompt_templates import PromptTemplates, PromptBuilder
        self.templates = PromptTemplates()
        self.builder = PromptBuilder()
    
    def test_emotion_analysis_prompt(self):
        """测试情绪分析Prompt"""
        prompt = self.templates.get_emotion_analysis_prompt("今天心情很好！")
        
        self.assertIn("你是一个温暖的情绪分析专家", prompt)
        self.assertIn("今天心情很好！", prompt)
    
    def test_weekly_report_prompt(self):
        """测试周报Prompt"""
        prompt = self.templates.get_weekly_report_prompt(
            count=7,
            emotions='{"喜悦": 3}',
            keywords=["工作", "运动"],
            avg_sentiment=0.65,
            exercise_count=5,
            total_minutes=180,
            start_date="2024-01-15",
            end_date="2024-01-21"
        )
        
        self.assertIn("7", prompt)
        self.assertIn("2024-01-15", prompt)
    
    def test_suggestion_prompt(self):
        """测试建议Prompt"""
        prompt = self.templates.get_suggestion_prompt(
            content="今天工作压力很大",
            emotion="焦虑",
            intensity="中等",
            activities=["工作"],
            keywords=["压力"]
        )
        
        self.assertIn("今天工作压力很大", prompt)
        self.assertIn("焦虑", prompt)
    
    def test_daily_encouragement_prompt(self):
        """测试每日鼓励Prompt"""
        prompt = self.templates.get_daily_encouragement_prompt("今天心情很好！")
        
        self.assertIn("今天心情很好！", prompt)
    
    def test_prompt_builder(self):
        """测试Prompt构建器"""
        base = "你好{user}，今天是{day}"
        context = {"user": "小明", "day": "星期一"}
        
        result = self.builder.build_context_aware_prompt(base, context)
        
        self.assertEqual(result, "你好小明，今天是星期一")
    
    def test_build_analysis_prompt(self):
        """测试构建分析Prompt"""
        prompt = self.builder.build_analysis_prompt(
            content="今天心情很好！"
        )
        
        self.assertIn("今天心情很好！", prompt)
        self.assertIn("温暖的情绪分析专家", prompt)


def run_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestEmotionAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestEmotionKeywordDictionary))
    suite.addTests(loader.loadTestsFromTestCase(TestPromptTemplates))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
