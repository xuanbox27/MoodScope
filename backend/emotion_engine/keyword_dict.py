"""
情绪关键词词典
用于增强情绪分析的准确性和细粒度分类

包含：
- 基础情绪词
- 强度副词
- 否定词
- 领域特定词
"""

from typing import Dict, List, Set
from enum import Enum


class EmotionCategory(Enum):
    """情绪大类"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class IntensityLevel(Enum):
    """强度等级"""
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"
    VERY_STRONG = "very_strong"


# 基础正面情绪词
POSITIVE_EMOTIONS: Set[str] = {
    "开心", "高兴", "快乐", "愉快", "喜悦", "兴奋", "激动", "惊喜",
    "满意", "满足", "欣慰", "安心", "放心", "轻松", "自在", "悠闲",
    "幸福", "甜蜜", "温馨", "温暖", "感动", "感恩", "感谢", "感激",
    "骄傲", "自豪", "自信", "成就感", "满足感", "优越感",
    "顺利", "成功", "进步", "成长", "突破", "收获", "达成",
    "棒", "优秀", "出色", "厉害", "强大", "完美", "精彩",
    "期待", "希望", "憧憬", "向往", "盼望", "渴望"
}

# 基础负面情绪词
NEGATIVE_EMOTIONS: Set[str] = {
    "难过", "悲伤", "伤心", "痛苦", "心碎", "绝望", "失落", "沮丧",
    "灰心", "气馁", "挫败", "失败", "挫折", "打击", "受伤",
    "焦虑", "担忧", "紧张", "不安", "恐惧", "害怕", "惊慌", "心慌",
    "生气", "愤怒", "恼火", "烦躁", "不爽", "讨厌", "厌恶", "恶心",
    "疲惫", "累", "疲倦", "困倦", "乏力", "没精神", "疲倦",
    "压力", "压抑", "沉闷", "抑郁", "郁闷", "苦闷", "煎熬",
    "孤单", "孤独", "寂寞", "无助", "无奈", "无力", "无能",
    "后悔", "遗憾", "可惜", "自责", "内疚", "愧疚", "抱歉"
}

# 中性情绪词
NEUTRAL_EMOTIONS: Set[str] = {
    "平静", "平和", "宁静", "安稳", "安定", "淡定", "从容",
    "普通", "一般", "平常", "正常", "还好", "还行", "无所谓",
    "麻木", "漠然", "冷漠", "平淡", "索然", "无趣"
}

# 强度副词
INTENSIFIERS: Dict[str, IntensityLevel] = {
    "非常": IntensityLevel.STRONG,
    "特别": IntensityLevel.STRONG,
    "十分": IntensityLevel.STRONG,
    "相当": IntensityLevel.STRONG,
    "很": IntensityLevel.MODERATE,
    "挺": IntensityLevel.MODERATE,
    "比较": IntensityLevel.MODERATE,
    "略": IntensityLevel.WEAK,
    "稍微": IntensityLevel.WEAK,
    "有点": IntensityLevel.WEAK,
    "极其": IntensityLevel.VERY_STRONG,
    "超级": IntensityLevel.VERY_STRONG,
    "极度": IntensityLevel.VERY_STRONG,
    "简直": IntensityLevel.VERY_STRONG
}

# 否定词
NEGATIONS: Set[str] = {
    "不", "没", "无", "非", "别", "未", "莫", "勿",
    "没有", "不是", "不会", "不能", "不要", "别再",
    "不至于", "不至于吧", "没那么", "不至于"
}

# 程度减弱词
DIMINISHERS: Set[str] = {
    "有点", "稍微", "略微", "略", "有些", "几分",
    "不算", "不太", "不怎么", "不至于"
}

# 工作相关词
WORK_KEYWORDS: Set[str] = {
    "工作", "上班", "加班", "开会", "会议", "汇报", "项目",
    "任务", "deadline", "截止日期", "期限", "进度", "计划",
    "领导", "老板", "同事", "团队", "合作", "沟通",
    "业绩", "考核", "KPI", "目标", "指标", "压力",
    "请假", "下班", "出差", "面试", "入职", "离职", "辞职"
}

# 学习相关词
STUDY_KEYWORDS: Set[str] = {
    "学习", "上课", "听课", "作业", "考试", "测验", "复习",
    "预习", "课程", "论文", "毕业", "学分", "成绩", "分数",
    "考研", "考公", "考证", "培训", "学习", "笔记", "作业"
}

# 生活相关词
LIFE_KEYWORDS: Set[str] = {
    "吃饭", "睡觉", "起床", "做饭", "家务", "购物", "逛街",
    "电影", "音乐", "阅读", "游戏", "旅游", "旅行", "散步",
    "运动", "跑步", "健身", "瑜伽", "游泳", "骑车", "打球"
}

# 人际关系相关词
RELATIONSHIP_KEYWORDS: Set[str] = {
    "家人", "父母", "爸爸", "妈妈", "爱人", "老婆", "老公",
    "恋人", "对象", "朋友", "闺蜜", "兄弟", "同事", "同学",
    "老师", "学生", "客户", "聊天", "见面", "约会", "聚会"
}

# 健康相关词
HEALTH_KEYWORDS: Set[str] = {
    "身体", "健康", "生病", "感冒", "发烧", "头痛", "肚子疼",
    "睡眠", "失眠", "多梦", "困", "累", "疲惫", "休息",
    "运动", "锻炼", "健身", "跑步", "瑜伽", "体检"
}


class EmotionKeywordDictionary:
    """情绪关键词词典类"""
    
    def __init__(self):
        self._positive_cache = None
        self._negative_cache = None
        self._all_emotions_cache = None
    
    @property
    def POSITIVE_EMOTIONS(self) -> Set[str]:
        return POSITIVE_EMOTIONS
    
    @property
    def NEGATIVE_EMOTIONS(self) -> Set[str]:
        return NEGATIVE_EMOTIONS
    
    @property
    def NEUTRAL_EMOTIONS(self) -> Set[str]:
        return NEUTRAL_EMOTIONS
    
    @property
    def ALL_EMOTIONS(self) -> Set[str]:
        if self._all_emotions_cache is None:
            self._all_emotions_cache = (
                POSITIVE_EMOTIONS | 
                NEGATIVE_EMOTIONS | 
                NEUTRAL_EMOTIONS
            )
        return self._all_emotions_cache
    
    def get_emotion_category(self, word: str) -> EmotionCategory:
        if word in POSITIVE_EMOTIONS:
            return EmotionCategory.POSITIVE
        elif word in NEGATIVE_EMOTIONS:
            return EmotionCategory.NEGATIVE
        elif word in NEUTRAL_EMOTIONS:
            return EmotionCategory.NEUTRAL
        else:
            return EmotionCategory.NEUTRAL
    
    def count_emotion_words(self, text: str) -> Dict[EmotionCategory, int]:
        counts = {
            EmotionCategory.POSITIVE: 0,
            EmotionCategory.NEGATIVE: 0,
            EmotionCategory.NEUTRAL: 0
        }
        
        text_lower = text.lower()
        
        for word in POSITIVE_EMOTIONS:
            if word in text_lower:
                counts[EmotionCategory.POSITIVE] += 1
        
        for word in NEGATIVE_EMOTIONS:
            if word in text_lower:
                counts[EmotionCategory.NEGATIVE] += 1
        
        for word in NEUTRAL_EMOTIONS:
            if word in text_lower:
                counts[EmotionCategory.NEUTRAL] += 1
        
        return counts
    
    def get_intensity(self, text: str) -> IntensityLevel:
        max_intensity = IntensityLevel.WEAK
        
        for word, level in INTENSIFIERS.items():
            if word in text:
                if level.value > max_intensity.value:
                    max_intensity = level
        
        has_negation = any(neg in text for neg in NEGATIONS)
        
        if has_negation:
            if max_intensity == IntensityLevel.STRONG:
                return IntensityLevel.MODERATE
            elif max_intensity == IntensityLevel.VERY_STRONG:
                return IntensityLevel.STRONG
        
        return max_intensity
    
    def is_negated(self, text: str, word: str) -> bool:
        for neg in NEGATIONS:
            if neg + word in text:
                return True
        return False
    
    def extract_context_keywords(self, text: str) -> Dict[str, List[str]]:
        result = {}
        
        for category, keywords in [
            ("工作", WORK_KEYWORDS),
            ("学习", STUDY_KEYWORDS),
            ("生活", LIFE_KEYWORDS),
            ("人际关系", RELATIONSHIP_KEYWORDS),
            ("健康", HEALTH_KEYWORDS)
        ]:
            matched = [kw for kw in keywords if kw in text]
            if matched:
                result[category] = matched
        
        return result
    
    def get_suggestion_keyword(self, emotion: str) -> List[str]:
        suggestions = {
            "喜悦": ["分享", "庆祝", "感恩", "记录"],
            "平静": ["冥想", "阅读", "散步", "感恩"],
            "焦虑": ["深呼吸", "运动", "分解任务", "休息"],
            "低落": ["运动", "倾诉", "休息", "自我关怀"],
            "愤怒": ["冷静", "暂停", "沟通", "运动"],
            "疲惫": ["休息", "睡眠", "放松", "请假"],
            "感恩": ["表达", "感谢", "记录", "回报"],
            "期待": ["计划", "准备", "行动", "目标"]
        }
        return suggestions.get(emotion, ["自我关怀"])


def get_dictionary() -> EmotionKeywordDictionary:
    return EmotionKeywordDictionary()


if __name__ == "__main__":
    dictionary = EmotionKeywordDictionary()
    
    test_texts = [
        "今天项目汇报很成功，老板很满意！",
        "加班到很晚，压力很大，感觉很焦虑。",
        "和家人一起吃饭聊天，感觉很温馨。",
        "考试没考好，心情很失落。"
    ]
    
    print("=" * 60)
    print("情绪关键词词典测试")
    print("=" * 60)
    
    for text in test_texts:
        print(f"\n文本: {text}")
        counts = dictionary.count_emotion_words(text)
        print(f"情绪统计: 正面={counts[EmotionCategory.POSITIVE]}, "
              f"负面={counts[EmotionCategory.NEGATIVE]}, "
              f"中性={counts[EmotionCategory.NEUTRAL]}")
        
        intensity = dictionary.get_intensity(text)
        print(f"强度等级: {intensity.value}")
        
        context = dictionary.extract_context_keywords(text)
        print(f"上下文领域: {context}")
        
        print("-" * 60)
