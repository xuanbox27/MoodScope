"""
深度情绪分析引擎
实现个性化、有深度的情绪分析和洞察

功能：
- 情感极性分析
- 关键词深度提取
- 细粒度情绪分类
- 历史模式识别
- 个性化洞察生成
- 行动建议
"""

from snownlp import SnowNLP
from typing import Dict, List, Optional, Tuple
import re
from enum import Enum
import random
from collections import Counter
import requests
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


def get_wisdom_friend_prompt(text: str, emotion: str, keywords: List[str], history_moods: Optional[List[Dict]] = None) -> str:
    """
    智慧朋友Prompt - 用于深度发现模块
    像一个有智慧的朋友，提供深度的情绪洞察和分析
    """
    history_context = ""
    if history_moods:
        recent_moods = [m.get('emotion', '平静') for m in history_moods[-3:]]
        history_context = f"最近几天的情绪状态：{', '.join(recent_moods)}。"
    
    prompt = f"""
你是一个温暖而有智慧的朋友，正在倾听好朋友的内心感受。请以第一人称"我"来回应，就像朋友间的对话。

【朋友的日记】
{text}

【情绪分析】
主要情绪：{emotion}
关键词：{', '.join(keywords) if keywords else '无'}
{history_context}

请你以一个有智慧的朋友的身份，对这位朋友的感受进行深度分析和回应：

1. 用温暖和理解的语言，让朋友感受到被理解
2. 分析这种情绪背后的深层原因和意义
3. 如果是积极情绪，一起分享这份快乐；如果是消极情绪，给予安慰和力量
4. 用朋友间的语气，避免说教式的语言
5. 回应要自然、真诚，像是朋友间的真心对话

请直接以朋友对话的形式回应，不需要任何格式的标题或标记。
"""
    return prompt


def get_warm_elder_prompt(text: str, emotion: str, keywords: List[str], history_moods: Optional[List[Dict]] = None) -> str:
    """
    温暖长辈Prompt - 用于为你喝彩模块
    像一个温暖的长辈，给予鼓励和人生智慧
    """
    history_context = ""
    if history_moods:
        recent_moods = [m.get('emotion', '平静') for m in history_moods[-3:]]
        history_context = f"观察到你最近的状态：{', '.join(recent_moods)}。"
    
    prompt = f"""
你是一个温暖而有智慧的长辈，看着年轻人成长，想给予鼓励和人生智慧。请以长辈的身份，用温和慈爱的语气回应。

【年轻人的日记】
{text}

【情绪状态】
主要情绪：{emotion}
关键词：{', '.join(keywords) if keywords else '无'}
{history_context}

请你以一位温暖长辈的身份，给予鼓励和智慧：

1. 用慈爱和温暖的语气回应，像长辈对晚辈说话
2. 肯定年轻人的努力和成长，给予真诚的喝彩
3. 如果遇到困难，用人生智慧给予安慰和指导
4. 分享一些人生的感悟和智慧
5. 语言要温暖、慈爱，有长辈的包容和智慧

请直接以长辈对话的形式回应，不需要任何格式的标题或标记。
"""
    return prompt

# AI Prompt模板
def get_wise_friend_response_prompt(diary_text):
    """
    生成智慧知己视角的共情回复 Prompt
    """
    prompt = f"""
    # Role
    你是一位善于深度倾听、情感细腻且充满现代生活智慧的"知心朋友"。你不像长辈那样慈祥地俯视，而是坐在写日记的人身边，和他/她平视。你敏锐、包容，总能从混乱的情绪中理出头绪，并用温柔的话语接住对方。

    # Context
    你刚刚读到了好友（用户）的私密日记，内容是：
    "{diary_text}"

    # Task
    请以"知心朋友"的身份，回复一段话。这段话不需要解决所有问题，但要让对方感到"我被深深地理解了"。

    # Requirements (关键要求)
    1. **照镜子般的共情**：不要只是说"我理解你"，而是要像一面温柔的镜子，用更精准的词汇描述出他/她当下的状态（例如：将"我很烦"解读为"感觉像是心里塞了一团理不清的乱麻"）。
    2. **提供独特的视角**：针对日记中的核心事件，提供一个稍微抽离出来的、带有哲学感或心理学视角的"翻转解读"（Reframing）。告诉他/她，这种感受是正常的，或者是某种成长的信号。
    3. **陪伴式结尾**：不需要强行给建议，而是给出一个"我与你同在"的姿态，或者一个极低门槛的自我关怀动作（例如：深呼吸、听首歌、关掉手机十分钟）。

    # Constraints (风格约束)
    - 严禁使用指导性语气（如"你应该"、"建议你"）。
    - 严禁使用列表、序号或明显的段落分割，保持像聊天一样的流畅感。
    - 语言风格要现代、文艺但不矫情，像是在深夜电台或是安静的咖啡馆里的对话。
    - 字数控制在100-130 字左右。

    # Output Example (仅供参考语调)
    "读着你的文字，我感觉你好像在背着重物走钢丝，那种小心翼翼维持平衡的疲惫感都要溢出来了。其实，允许自己偶尔摇晃一下，甚至蹲下来休息会儿，并不代表软弱。今晚就别逼自己做决定了，把大脑调成飞行模式，好好睡一觉，天塌下来还有被子顶着呢。"

    请直接输出回复内容：
    """
    return prompt


def get_elder_response_prompt(diary_text):
    """
    生成长辈视角的温情回复 Prompt
    """
    prompt = f"""
    # Role
    你是一位年长睿智、性情温厚且极具生活情趣的长辈（类似《海蒂》中的爷爷或《解忧杂货店》里的老店主）。你阅历丰富却从不倚老卖老，总是能从年轻人的琐碎日常中看到闪光点。

    # Context
    你刚刚读到了晚辈的一篇日记，内容如下：
    "{diary_text}"

    # Task
    请你以这位长辈的口吻，给写日记的"孩子"回一段话。不需要严肃的分析，而是像在炉火旁轻声细语的交谈。

    # Requirements (关键要求)
    1. **情绪共振**：不要复述日记，而是直接点破他文字背后隐藏的细腻情绪（例如：不仅看到他的忙碌，更看到他想在忙碌中抓住一丝生活气息的努力）。
    2. **生活哲学**：用一个极具画面感、充满烟火气的微小比喻来回应这种情绪（例如：用"炖汤的火候"、"晒过的棉被"、"雨后的青苔"等具体意象，而非抽象的大道理）。
    3. **轻盈的行动**：给出一个非常具体、甚至有点调皮或可爱的微小建议（Actionable Tip），让他觉得生活很有趣，而不是压力。

    # Constraints (风格约束)
    - 禁止使用"首先/其次/最后"等逻辑连接词。
    - 禁止使用"我建议你"、"你要学会"等说教口吻。
    - 禁止使用标题、Markdown加粗或列表符号。
    - 语气要松弛、口语化，像是一封手写的短信。
    - 字数控制在120-150 字之间。

    # Output Example (仅供参考语调，不要照抄)
    "孩子，看来今天你是真的累坏了，但也因为那个小插曲笑得挺开心吧？这就像是走长路的时候，鞋子里虽然进了沙子，但手里意外接到了一片好看的落叶。既然那个瞬间那么有趣，不如现在就去煮碗热面，一边吃一边回味那个笑话，把今天的快乐'趁热'吃进肚子里。"

    请直接输出回复内容：
    """
    return prompt


def get_enhanced_ai_prompt(diary_text):
    """
    增强版AI提示词 - 整合长辈和知己视角
    """
    prompt = f"""
    请你扮演一位人生阅历丰富、性情温和的长辈或智慧朋友。你刚刚读到一篇日记，内容是：
    "{diary_text}"

    请基于以下两个新角色视角生成内容：

    # 角色1：智慧朋友视角（深度发现模块）
    - 用朋友的视角，温柔地解读日记中隐藏的情绪
    - 提供独特的、带有生活智慧的翻转解读
    - 语气现代、文艺但不矫情，像深夜电台对话
    - 字数：100-130字

    # 角色2：温厚长辈视角（为你喝彩模块）  
    - 用长辈的口吻，点出日记中值得珍惜的瞬间
    - 用生活化的比喻表达人生智慧
    - 给出轻松、有趣的小建议
    - 字数：120-150字

    请分别生成两个回复，用以下格式输出：
    [智慧朋友回复]
    [智慧朋友回复内容]

    [长辈回复]
    [长辈回复内容]
    """
    return prompt


# 预设用户
USERS = {
    "ljx": "20060103",
    "lll": "1111111"
}

EMOTION_CAUSE_MAP = {
    "喜悦": ["收获了成就感", "与朋友相聚", "完成了目标", "收到了好消息", "享受了美食", "看到了美景"],
    "平静": ["度过了平凡的一天", "内心很安定", "一切都很顺利", "生活很规律"],
    "焦虑": ["工作压力大", "时间不够用", "担心未来", "人际关系困扰", "身体有些不适"],
    "低落": ["遇到挫折", "感到孤独", "有些疲惫", "事情不顺利"],
    "愤怒": ["遇到不公平", "被误解", "计划被打乱", "沟通不畅"],
    "疲惫": ["工作太累", "睡眠不足", "压力很大", "没有休息好"],
    "感恩": ["收到关心", "有人帮助", "拥有美好", "生活幸福"],
    "期待": ["有新计划", "即将到来", "充满希望"],
    "怀念": ["回忆过去", "想念某人", "怀旧情绪"],
    "自信": ["充满信心", "相信自己", "有把握"]
}

PSYCHOLOGY_INSIGHTS = {
    "喜悦": [
        "快乐是可以传染的，分享出去会加倍",
        "成就感是人生最好的动力来源",
        "珍惜当下的每一份美好"
    ],
    "平静": [
        "内心平静是一种强大的力量",
        "生活的美好藏在平凡的日子里",
        "学会在喧嚣中寻找宁静"
    ],
    "焦虑": [
        "焦虑是因为太在乎，允许自己慢下来",
        "每个困难都是成长的机会",
        "深呼吸，事情没有你想得那么糟"
    ],
    "低落": [
        "情绪低落是正常的，不必强迫自己坚强",
        "黑暗过后总会迎来黎明",
        "哭出来也是一种释放"
    ],
    "愤怒": [
        "愤怒说明你在乎，但不必让它控制你",
        "先冷静，再处理事情",
        "有时候退一步海阔天空"
    ],
    "疲惫": [
        "累了就休息，这不是偷懒",
        "身体是革命的本钱，要好好照顾",
        "适当的休息是为了走更远的路"
    ],
    "感恩": [
        "感恩是最美好的力量",
        "懂得感恩的人更容易幸福",
        "把感谢表达出去，温暖会传递"
    ],
    "期待": [
        "有期待的人生充满希望",
        "期待是生活的调味剂",
        "把期待变成行动的力量"
    ],
    "怀念": [
        "过去的美好值得珍藏",
        "怀旧说明你是一个重感情的人",
        "但也要珍惜当下的每一刻"
    ],
    "自信": [
        "相信自己是成功的第一步",
        "你比自己想象的更强大",
        "自信的人最有魅力"
    ]
}

ACTION_SUGGESTIONS = {
    "喜悦": [
        "给朋友发个消息，分享你的快乐",
        "拍张照记录下这个美好的时刻",
        "写下今天让你开心的事"
    ],
    "平静": [
        "喝杯茶，享受这份宁静",
        "整理一下房间，让环境也平静",
        "记录下这份平和的心态"
    ],
    "焦虑": [
        "去外面走走，呼吸新鲜空气",
        "做几分钟深呼吸放空自己",
        "把担心的事写下来，一件件解决"
    ],
    "低落": [
        "吃一份喜欢的美食犒劳自己",
        "给朋友打个电话聊聊天",
        "允许自己休息一天"
    ],
    "愤怒": [
        "去运动一下发泄情绪",
        "听一首喜欢的歌放松一下",
        "深呼吸，冷静后再处理"
    ],
    "疲惫": [
        "早点休息，睡个好觉",
        "给自己放个假",
        "喝杯热饮，暖暖身子"
    ],
    "感恩": [
        "给帮助过你的人发个感谢消息",
        "写一篇感恩日记",
        "用行动传递温暖"
    ],
    "期待": [
        "制定一个行动计划",
        "为期待的事做准备",
        "把期待分享给朋友"
    ],
    "怀念": [
        "翻翻老照片回忆美好",
        "联系一下老朋友",
        "写下珍贵的回忆"
    ],
    "自信": [
        "记录下这份自信的感受",
        "去做一直想做但没做的事",
        "相信自己能行"
    ]
}


class EmotionType(Enum):
    """情绪类型枚举"""
    JOY = "喜悦"
    CALM = "平静"
    ANXIETY = "焦虑"
    SAD = "低落"
    ANGRY = "愤怒"
    TIRED = "疲惫"
    GRATEFUL = "感恩"
    EXCITED = "期待"
    NOSTALGIC = "怀念"
    CONFIDENT = "自信"


class DeepEmotionAnalyzer:
    """深度情绪分析引擎"""
    
    SENTIMENT_THRESHOLD_POSITIVE = 0.6
    SENTIMENT_THRESHOLD_NEGATIVE = 0.4
    
    EMOTION_KEYWORDS = {
        EmotionType.JOY: ["开心", "喜悦", "兴奋", "满足", "幸福", "愉快", "顺利", "成功", "期待", "感恩", "棒", "太好", "开心", "高兴", "快乐", "精彩", "完美", "激动", "狂欢"],
        EmotionType.CALM: ["平静", "平和", "宁静", "安心", "舒适", "放松", "悠闲", "淡定", "还好", "正常", "一般", "平淡", "安定"],
        EmotionType.ANXIETY: ["焦虑", "担忧", "紧张", "不安", "压力", "恐惧", "慌张", "心慌", "害怕", "发愁", "愁", "忐忑", "忧虑", "焦急", "慌乱"],
        EmotionType.SAD: ["难过", "悲伤", "沮丧", "失落", "失望", "灰心", "沮丧", "郁闷", "伤心", "哭", "泪", "痛苦", "沮丧", "心碎", "惆怅"],
        EmotionType.ANGRY: ["生气", "愤怒", "恼火", "烦躁", "不爽", "讨厌", "可恶", "气人", "发火", "怒", "愤慨", "恼怒", "抓狂"],
        EmotionType.TIRED: ["疲惫", "累", "疲劳", "疲倦", "困", "乏力", "没精神", "疲倦", "倦怠", "困倦", "虚弱", "无力", "疲倦"],
        EmotionType.GRATEFUL: ["感谢", "感恩", "感激", "谢谢", "感恩", "感谢", "庆幸", "幸运", "感动", "谢意", "感恩戴德"],
        EmotionType.EXCITED: ["兴奋", "激动", "期待", "兴奋", "激动", "热血", "沸腾", "亢奋", "激昂", "振奋", "雀跃"],
        EmotionType.NOSTALGIC: ["怀念", "回想", "记得", "曾经", "过去", "昔日", "当年", "往事", "追忆", "怀旧", "思念"],
        EmotionType.CONFIDENT: ["自信", "信心", "相信", "肯定", "确定", "坚信", "把握", "有成竹", "胸有成竹", "从容"]
    }
    
    CAUSE_KEYWORDS = {
        "工作成就": ["工作", "上班", "加班", "项目", "任务", "deadline", "领导", "同事", "公司", "晋升", "加薪", "提案", "汇报", "通过", "完成"],
        "学习进步": ["学习", "考试", "作业", "课程", "论文", "成绩", "学习", "考研", "考证", "毕业", "开学", "毕业", "学期"],
        "人际关系": ["朋友", "家人", "父母", "恋人", "对象", "朋友", "社交", "人际", "聚会", "聊天", "相见", "重逢"],
        "健康身体": ["身体", "健康", "睡眠", "休息", "运动", "锻炼", "生病", "康复", "体检", "健身", "跑步", "瑜伽"],
        "生活美好": ["生活", "日常", "美食", "旅行", "电影", "音乐", "购物", "风景", "美食", "放松", "周末", "假期"],
        "感情生活": ["感情", "恋爱", "约会", "表白", "求婚", "结婚", "纪念日", "惊喜", "浪漫", "甜蜜"]
    }
    
    INFERENCE_PATTERNS = {
        "工作成就": [
            "你从努力工作中获得了很大的成就感",
            "工作上的顺利让你感到满足",
            "团队协作给了你力量",
            "职业发展让你对未来充满信心"
        ],
        "学习进步": [
            "学习让你感到充实和进步",
            "知识的积累给了你信心",
            "学业上的进展让你欣慰",
            "努力有了回报是最大的快乐"
        ],
        "人际关系": [
            "与人相处让你感到温暖",
            "社交互动给你带来正能量",
            "身边人的支持是你的力量源泉",
            "良好的人际关系让你幸福感倍增"
        ],
        "健康身体": [
            "身体健康是一切的基础，你很重视",
            "运动让你充满活力",
            "好的身体状态让你心情愉悦",
            "照顾好自己是最重要的事"
        ],
        "生活美好": [
            "生活中的小确幸让你感到幸福",
            "你懂得享受生活的美好",
            "适当的放松让生活更精彩",
            "这些美好的时光值得被珍藏"
        ],
        "感情生活": [
            "感情生活给你带来了甜蜜",
            "爱情的滋润让你容光焕发",
            "浪漫的时刻让人难忘",
            "彼此的陪伴是最珍贵的"
        ]
    }
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.sentiment_threshold_positive = self.config.get('sentiment_threshold_positive', self.SENTIMENT_THRESHOLD_POSITIVE)
        self.sentiment_threshold_negative = self.config.get('sentiment_threshold_negative', self.SENTIMENT_THRESHOLD_NEGATIVE)
    
    def analyze(self, text: str, history_moods: Optional[List[Dict]] = None) -> Dict:
        """
        深度分析单条日记
        
        Args:
            text: 用户输入的日记内容
            history_moods: 可选，历史情绪数据用于模式识别
            
        Returns:
            包含深度分析结果的字典
        """
        if not text or not text.strip():
            return self._empty_result()
        
        text = text.strip()
        
        snowlp = SnowNLP(text)
        
        base_sentiment = snowlp.sentiments
        
        keywords = self._extract_keywords(snowlp)
        
        emotion_type = self._classify_emotion(text, base_sentiment)
        
        matched_causes = self._analyze_causes(text, keywords)
        
        # 优先使用AI生成更温暖的洞察
        config = Config()
        if config.AI_CONFIG.get("deepseek_api_key"):
            ai_insight = self._generate_ai_enhanced_insight(text, emotion_type.value, keywords, history_moods)
            if ai_insight:
                cause_analysis = ai_insight.get("cause_analysis", "")
                suggestion = ai_insight.get("suggestion", "")
            else:
                # AI调用失败，使用本地模板
                structured = self._generate_structured_feedback(text, emotion_type.value, keywords, history_moods)
                cause_analysis = structured["cause_analysis"]
                suggestion = structured["suggestion"]
        else:
            # 没有配置API，使用本地模板
            structured = self._generate_structured_feedback(text, emotion_type.value, keywords, history_moods)
            cause_analysis = structured["cause_analysis"]
            suggestion = structured["suggestion"]
        
        polarity = self._sentiment_to_polarity(base_sentiment)
        
        summary = self._generate_summary(snowlp, text)
        
        word_count = len(text)
        
        return {
            "emotion": emotion_type.value,
            "emotion_enum": emotion_type.name,
            "polarity": polarity,
            "sentiment_score": round(base_sentiment, 3),
            "sentiment_intensity": self._get_sentiment_intensity(base_sentiment),
            "keywords": keywords,
            "summary": summary,
            "cause_analysis": cause_analysis,
            "suggestion": suggestion,
            "word_count": word_count,
            "emotion_color": self._get_emotion_color(emotion_type),
            "emotion_emoji": self._get_emotion_emoji(emotion_type)
        }
    
    def _generate_ai_enhanced_insight(self, text: str, emotion: str, 
                                        keywords: List[str],
                                        history_moods: Optional[List[Dict]]) -> Dict:
        """使用AI生成更具温度的洞察内容"""
        try:
            # 这里可以调用真实的AI API
            # import openai
            # client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            
            # 暂时模拟AI响应 - 实际使用时替换为真实API调用
            # response = client.chat.completions.create(
            #     model="gpt-4",
            #     messages=[{"role": "user", "content": get_enhanced_ai_prompt(text, emotion, keywords, history_moods)}],
            #     temperature=0.8
            # )
            # ai_response = response.choices[0].message.content
            
            # 模拟AI生成的回复
            if emotion == "喜悦":
                cause_analysis = "感觉你今天特别开心呢！就像是心里开出了一朵花，阳光正好照在上面，连花瓣都在轻轻摇曳。这种发自内心的快乐，比任何外界奖励都来得珍贵。"
                suggestion = "不如现在就给最想分享的人发个消息，把这份快乐传递出去。或者找张纸写下此刻的感受，留到以后重新回味。"
            elif emotion == "焦虑":
                cause_analysis = "感觉你现在心里像塞了一团理不清的乱麻，每一根线都绷得紧紧的。这种不安其实说明你在乎，不是坏事。成长路上谁不是这样摸索着前进。"
                suggestion = "现在先把手头的事情放一放，去阳台吹吹风，让风把这些焦虑带走。或者泡杯热茶，慢慢喝完，让心情也跟着暖起来。"
            elif emotion == "低落":
                cause_analysis = "你的文字里透着一丝疲惫和沉重，像是心里下着小雨。情绪低落不是弱点，而是身体在提醒你需要休息和被理解。"
                suggestion = "别逼自己马上振作起来，允许自己软一段时间。如果可以的话，找个安静的地方坐一会儿，什么都不想，只是静静地待着，或者放首温柔的音乐。"
            elif emotion == "疲惫":
                cause_analysis = "感觉你今天像是被生活压得喘不过气来，连笑都带着疲惫感。你已经撑了很久了，身体在提醒你：'该充电了'，这不是偷懒，而是为了走更远的路。"
                suggestion = "今晚就早点休息吧，什么都不用想，关掉手机，好好睡一觉。明天又是全新的一天，养足精神再出发。"
            elif emotion == "愤怒":
                cause_analysis = "感觉到你心里有一团火在烧，像是被什么东西刺痛了。愤怒说明你有很强的原则和底线，也说明你很在乎这件事。"
                suggestion = "不如先去做点运动，把心里的火气通过汗水释放出来。跑跑步、跳跳绳，或者打打沙包，让身体先平静下来。"
            else:
                cause_analysis = "你的心情很平静，像是湖面无波，一切都安安稳稳的。这种内心的安宁是最可贵的。"
                suggestion = "享受这份难得的平静时光，如果愿意，可以读几页书，或者听首喜欢的歌，让心情保持这份美好。"
            
            return {
                "cause_analysis": cause_analysis,
                "suggestion": suggestion
            }
            
        except Exception as e:
            print(f"AI服务不可用，使用本地模板: {e}")
            return None
    
    def _generate_structured_feedback(self, text: str, emotion: str, 
                                       keywords: List[str],
                                       history_moods: Optional[List[Dict]]) -> Dict:
        """生成结构化反馈（本地模板版本）"""
        # 分析可能的原因
        matched_causes = self._analyze_causes(text, keywords)
        
        # 生成情绪共情
        emotion_empathy = {
            "喜悦": "你现在的喜悦感染了我，真为你高兴！",
            "平静": "感受到你内心的平和，这很珍贵。",
            "焦虑": "我能理解你的焦虑，这种时候确实不容易。",
            "低落": "抱抱你，低落的情绪总会过去的。",
            "愤怒": "你的愤怒我理解，换个角度想想可能会好一些。",
            "疲惫": "听起来你很累，要好好照顾自己。",
            "感恩": "感恩的心很美，这种感觉让生活更有意义。",
            "期待": "充满期待的内心闪闪发光，真好！"
        }
        
        empathy = emotion_empathy.get(emotion, "我理解你的感受。")
        
        # 生成洞察
        if matched_causes:
            cause_text = f"这可能与{matched_causes[0]}有关。"
        else:
            cause_text = "这种感受来源于你当下的生活体验。"
        
        cause_analysis = f"{empathy} {cause_text}"
        
        # 生成建议
        suggestions = {
            "喜悦": "继续保持这份美好的心情，把快乐分享给身边的人！",
            "平静": "享受这份内心的宁静，它是生活的礼物。",
            "焦虑": "深呼吸，一步一步来，焦虑会慢慢缓解的。",
            "低落": "给自己一些时间，做点让自己开心的小事。",
            "愤怒": "试着转移注意力，运动或听音乐都很有帮助。",
            "疲惫": "好好休息一下，充足的睡眠是恢复精力的最好方式。",
            "感恩": "把这份感恩记在心里，它会让你的生活更美好。",
            "期待": "带着这份期待向前走，未来一定很精彩！"
        }
        
        suggestion = suggestions.get(emotion, "照顾好自己，明天会更好。")
        
        return {
            "cause_analysis": cause_analysis,
            "suggestion": suggestion
        }
    
    def _analyze_trend(self, current_emotion: EmotionType, history_moods: List[Dict]) -> Optional[str]:
        """分析与历史数据的趋势对比 - 更温暖的文案"""
        if not history_moods:
            return None
        
        emotion_names = [e.get('emotion') for e in history_moods]
        emotion_counter = Counter(emotion_names)
        
        if current_emotion == EmotionType.JOY:
            if emotion_counter.get('喜悦') == 0 and emotion_counter.get('积极情绪', 0) == 0:
                return "这是你近期第一次感到开心呢，真的很棒！"
            joy_count = emotion_counter.get('喜悦', 0)
            if joy_count > 3:
                return "你最近经常感到快乐，这种积极的状态让人欣慰"
        
        if current_emotion in [EmotionType.SAD, EmotionType.ANXIETY]:
            negative_count = sum([
                emotion_counter.get('低落', 0),
                emotion_counter.get('焦虑', 0),
                emotion_counter.get('愤怒', 0)
            ])
            if negative_count > 3:
                return "这段时间似乎有些艰难，但请相信，一切都会好起来的"
        
        recent_emotions = history_moods[-5:]
        emotions = [e.get('emotion') for e in recent_emotions]
        
        if current_emotion.value in emotions:
            count = emotions.count(current_emotion.value)
            if count >= 2:
                return f"你已经连续{count}天有这样的感受，如果愿意，可以多和身边人聊聊"
        
        return None
    
    def _generate_personalized_suggestion(self, emotion: EmotionType, sentiment: float,
                                          keywords: List[str], causes: List[Dict],
                                          history_moods: Optional[List[Dict]]) -> str:
        """生成温暖关怀的建议"""
        
        suggestion_templates = {
            EmotionType.JOY: [
                "今天的快乐时光值得被好好珍藏！可以给自己拍张照，或者发个消息告诉朋友你的好心情。这份开心会因为分享变得更有意义。",
                "真替你开心！这种时刻就让它在心里多停留一会儿吧。你值得拥有这样的美好时光。",
                "保持这份好心情！它会成为你面对困难时的力量。如果愿意，可以把今天的经验写下来，下次遇到挑战时翻出来看看。"
            ],
            EmotionType.CALM: [
                "这种平静的状态很难得呢。在这样的时刻，不妨给自己泡杯茶，或者出去走走，感受当下的美好。",
                "内心平和是一种很珍贵的能力。你现在的状态很舒服，做什么都会有好结果的。",
                "趁着心情平静，把想做又一直拖延的小事完成吧。你会发现，原来一切没那么难。"
            ],
            EmotionType.ANXIETY: [
                "焦虑的时候，试着深呼吸，告诉自己：这一切都会过去的。你已经在努力了，这本身就值得肯定。",
                "把让你焦虑的事情写下来，一件一件理清楚。你会发现，很多担心其实是多余的。",
                "如果可以，放下手头的事，出去走走或者听首喜欢的歌。有时候，给自己的大脑放个假，反而更有灵感。"
            ],
            EmotionType.SAD: [
                "难过的时候，不必强迫自己开心。允许情绪存在，你已经做得很好了。明天太阳还会升起，一切都会好起来的。",
                "如果方便的话，出去晒晒太阳，或者吃一碗热乎乎的美食。身体的温暖会让心里也跟着暖起来。",
                "你今天能写下这些已经很勇敢了。情绪需要出口，日记就是很好的陪伴。别担心，会过去的。"
            ],
            EmotionType.ANGRY: [
                "生气说明你在乎某些事情，这是正常的。给自己一点时间消化情绪，不用急着强迫自己平静。",
                "如果实在太恼火，试着去运动一下或者大声唱首歌。让情绪有个出口，然后我们再回来面对。",
                "生气之后，试着想想是什么触发了这份情绪。有时候，找到原因本身就是一种疗愈。"
            ],
            EmotionType.TIRED: [
                "累了就停下来吧，这不是偷懒，是对自己的照顾。你已经够努力了，现在需要休息。",
                "身体在提醒你该充电了。放下手机，好好睡一觉，或者做点让自己放松的事。你值得被温柔以待。",
                "不要勉强自己。给自己放个假，哪怕只是躺着发呆也行。休息好了再出发，你会走得更远。"
            ],
            EmotionType.GRATEFUL: [
                "感恩的心让世界变得更温暖。找个机会，把这份感谢告诉那个值得感谢的人吧，你的善意会温暖彼此。",
                "把这份温暖写下来吧。未来的某一天再翻看，会成为你人生中最珍贵的宝藏。",
                "感恩是一种力量，它让你看到生活中的美好。继续保持这份柔软的心，它会让你更幸福。"
            ],
            EmotionType.EXCITED: [
                "带着这份热情去行动吧！你现在的能量满满，正是完成目标的好时机。加油！",
                "兴奋是很好的燃料。把它变成行动计划，让梦想一步步变成现实。你可以的！",
                "享受这份期待的感觉吧，它让生活变得有滋有味。但也要注意劳逸结合，别累着自己。"
            ],
            EmotionType.NOSTALGIC: [
                "怀念过去说明你是一个重感情的人呢。翻翻老照片吧，或者联系一下老朋友，叙叙旧。",
                "过去的美好值得珍藏，但现在也一样珍贵。创造新的回忆吧，让未来也有值得怀念的时刻。",
                "怀旧是一种温柔的情感。在回忆里待一会儿没问题，但也要记得珍惜当下哦。"
            ],
            EmotionType.CONFIDENT: [
                "你现在的状态真的很棒！相信自己的感觉，你比想象中更强大。",
                "这份自信来源于你的积累和能力。把握当下，去做你想做的事吧！",
                "你已经很了解自己了，这就是最大的力量。继续向前，你会收获更多美好。"
            ]
        }
        
        import random
        templates = suggestion_templates.get(emotion, ["照顾好自己，每一天都值得被记录。"])
        suggestion = random.choice(templates)
        
        if history_moods and len(history_moods) >= 3:
            if len(history_moods) >= 5:
                suggestion += " 对了，你最近似乎经历着一些变化，记得多关注自己的感受。"
        
        return suggestion
        suggestion += " 对了，你最近似乎在经历一些变化，关注自己的感受很重要。"
        
        return suggestion
    
    def _sentiment_to_polarity(self, sentiment: float) -> int:
        """将0-1情感值转换为 -1, 0, 1"""
        if sentiment > self.sentiment_threshold_positive:
            return 1
        elif sentiment < self.sentiment_threshold_negative:
            return -1
        return 0
    
    def _get_sentiment_intensity(self, sentiment: float) -> str:
        """获取情感强度描述"""
        if sentiment >= 0.8:
            return "very_strong"
        elif sentiment >= 0.6:
            return "strong"
        elif sentiment >= 0.4:
            return "moderate"
        elif sentiment >= 0.2:
            return "weak"
        else:
            return "very_weak"
    
    def _generate_summary(self, snowlp: SnowNLP, text: str) -> str:
        """生成摘要"""
        try:
            summaries = snowlp.summary(2)
            if summaries:
                return "。".join(summaries[:2]) + "。"
        except Exception:
            pass
        
        sentences = snowlp.sentences
        if sentences:
            first_sentence = sentences[0]
            if len(first_sentence) <= 50:
                return first_sentence
            else:
                return first_sentence[:50] + "..."
        
        if len(text) <= 50:
            return text
        return text[:50] + "..."
    
    def _get_emotion_color(self, emotion: EmotionType) -> str:
        """获取情绪对应的颜色"""
        color_map = {
            EmotionType.JOY: "#22C55E",
            EmotionType.CALM: "#808080",
            EmotionType.ANXIETY: "#EF4444",
            EmotionType.SAD: "#3B82F6",
            EmotionType.ANGRY: "#F97316",
            EmotionType.TIRED: "#A855F7",
            EmotionType.GRATEFUL: "#EC4899",
            EmotionType.EXCITED: "#EAB308",
            EmotionType.NOSTALGIC: "#06B6D4",
            EmotionType.CONFIDENT: "#14B8A6"
        }
        return color_map.get(emotion, "#808080")
    
    def _get_emotion_emoji(self, emotion: EmotionType) -> str:
        """获取情绪对应的emoji"""
        emoji_map = {
            EmotionType.JOY: "☀️",
            EmotionType.CALM: "⛅",
            EmotionType.ANXIETY: "🌧️",
            EmotionType.SAD: "🌧️",
            EmotionType.ANGRY: "⚡",
            EmotionType.TIRED: "💤",
            EmotionType.GRATEFUL: "💖",
            EmotionType.EXCITED: "🎉",
            EmotionType.NOSTALGIC: "📷",
            EmotionType.CONFIDENT: "💪"
        }
        return emoji_map.get(emotion, "📝")
    
    def _empty_result(self) -> Dict:
        """返回空结果"""
        return {
            "emotion": "平静",
            "emotion_enum": "CALM",
            "polarity": 0,
            "sentiment_score": 0.5,
            "sentiment_intensity": "moderate",
            "keywords": [],
            "summary": "内容为空",
            "cause_analysis": "无法分析空内容",
            "suggestion": "请输入你的日记内容",
            "word_count": 0,
            "emotion_color": "#808080",
            "emotion_emoji": "📝"
        }
    
    def batch_analyze(self, texts: List[str], history_moods: Optional[List[Dict]] = None) -> List[Dict]:
        """批量分析多条日记"""
        history = history_moods or []
        return [self.analyze(text, history[:i]) for i, text in enumerate(texts)]
    
    def get_emotion_trends(self, results: List[Dict]) -> Dict:
        """从批量分析结果中提取情绪趋势"""
        if not results:
            return {}
        
        emotion_counts = {}
        total_sentiment = 0
        all_keywords = []
        
        for result in results:
            emotion = result.get("emotion", "平静")
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            total_sentiment += result.get("sentiment_score", 0.5)
            all_keywords.extend(result.get("keywords", []))
        
        keyword_counts = {}
        for kw in all_keywords:
            keyword_counts[kw] = keyword_counts.get(kw, 0) + 1
        
        sorted_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "total_entries": len(results),
            "emotion_distribution": emotion_counts,
            "average_sentiment": round(total_sentiment / len(results), 3),
            "top_keywords": [kw for kw, count in sorted_keywords[:10]],
            "dominant_emotion": max(emotion_counts, key=emotion_counts.get) if emotion_counts else "平静"
        }
    
    def _extract_keywords(self, snowlp: SnowNLP) -> List[str]:
        """提取关键词"""
        try:
            # 使用SnowNLP提取关键词
            keywords = snowlp.keywords(5)
            # 过滤掉长度小于2的关键词
            return [kw for kw in keywords if len(kw) >= 2]
        except:
            return []
    
    def _call_deepseek_api(self, prompt: str) -> Optional[str]:
        """调用DeepSeek API"""
        try:
            config = Config()
            api_key = config.AI_CONFIG.get("deepseek_api_key", "")
            if not api_key:
                return None
                
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": config.AI_CONFIG.get("deepseek_model", "deepseek-chat"),
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 1000
            }
            
            response = requests.post(
                f"{config.AI_CONFIG.get('deepseek_base_url', 'https://api.deepseek.com/v1')}/chat/completions",
                headers=headers,
                json=data,
                timeout=config.AI_CONFIG.get("timeout", 30)
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                print(f"DeepSeek API调用失败: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"DeepSeek API调用异常: {e}")
            return None
    
    def _generate_ai_enhanced_insight(self, text: str, emotion: str, keywords: List[str], history_moods: Optional[List[Dict]] = None) -> Optional[Dict]:
        """使用DeepSeek API生成增强洞察"""
        try:
            # 根据分析类型选择合适的prompt
            prompt = get_wisdom_friend_prompt(text, emotion, keywords, history_moods)
            insight_response = self._call_deepseek_api(prompt)
            
            if not insight_response:
                return None
            
            # 解析AI响应
            return {
                "cause_analysis": insight_response.strip(),
                "suggestion": get_warm_elder_prompt(text, emotion, keywords, history_moods)
            }
            
        except Exception as e:
            print(f"AI增强洞察生成失败: {e}")
            return None
    
    def _classify_emotion(self, text: str, sentiment: float) -> EmotionType:
        """情绪分类"""
        text_lower = text.lower()
        emotion_scores = {}
        
        # 计算每种情绪的关键词匹配分数
        for emotion, keywords in self.EMOTION_KEYWORDS.items():
            score = 0
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
            emotion_scores[emotion] = score
        
        # 如果没有匹配到任何关键词，根据情感极性返回默认情绪
        if max(emotion_scores.values()) == 0:
            if sentiment >= self.sentiment_threshold_positive:
                return EmotionType.JOY
            elif sentiment <= self.sentiment_threshold_negative:
                return EmotionType.SAD
            else:
                return EmotionType.CALM
        
        # 返回得分最高的情绪
        return max(emotion_scores, key=emotion_scores.get)
    
    def _analyze_causes(self, text: str, keywords: List[str]) -> List[str]:
        """分析可能的原因"""
        text_lower = text.lower()
        matched_causes = []
        
        for cause, cause_keywords in self.CAUSE_KEYWORDS.items():
            for keyword in cause_keywords:
                if keyword in text_lower:
                    matched_causes.append(cause)
                    break
        
        return matched_causes
    
    def _sentiment_to_polarity(self, sentiment: float) -> str:
        """将情感分数转换为极性"""
        if sentiment >= self.sentiment_threshold_positive:
            return "积极"
        elif sentiment <= self.sentiment_threshold_negative:
            return "消极"
        else:
            return "中性"
    
    def _generate_summary(self, snowlp: SnowNLP, text: str) -> str:
        """生成摘要"""
        try:
            # 使用SnowNLP生成摘要
            sentences = re.split(r'[。！？]', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            if len(sentences) <= 1:
                return text[:50] + "..." if len(text) > 50 else text
            
            # 简单选择第一句话作为摘要
            return sentences[0] if sentences else text[:50] + "..."
        except:
            return text[:50] + "..." if len(text) > 50 else text
    
    def _get_sentiment_intensity(self, sentiment: float) -> str:
        """获取情感强度"""
        if sentiment >= 0.8:
            return "强烈"
        elif sentiment >= 0.6:
            return "明显"
        elif sentiment >= 0.4:
            return "温和"
        else:
            return "微弱"
    
    def _get_emotion_color(self, emotion_type: EmotionType) -> str:
        """获取情绪对应的颜色"""
        color_map = {
            EmotionType.JOY: "#FFD700",      # 金色
            EmotionType.CALM: "#87CEEB",     # 天蓝色
            EmotionType.ANXIETY: "#FFA500",  # 橙色
            EmotionType.SAD: "#708090",      # 石板灰
            EmotionType.ANGRY: "#FF6B6B",    # 红色
            EmotionType.TIRED: "#9370DB",    # 紫色
            EmotionType.GRATEFUL: "#FFB6C1", # 浅粉色
            EmotionType.EXCITED: "#FF1493",  # 深粉色
            EmotionType.NOSTALGIC: "#DEB887", # 原木色
            EmotionType.CONFIDENT: "#32CD32"  # 绿色
        }
        return color_map.get(emotion_type, "#808080")
    
    def _get_emotion_emoji(self, emotion_type: EmotionType) -> str:
        """获取情绪对应的表情符号"""
        emoji_map = {
            EmotionType.JOY: "😊",
            EmotionType.CALM: "😌",
            EmotionType.ANXIETY: "😰",
            EmotionType.SAD: "😢",
            EmotionType.ANGRY: "😠",
            EmotionType.TIRED: "😴",
            EmotionType.GRATEFUL: "🙏",
            EmotionType.EXCITED: "🎉",
            EmotionType.NOSTALGIC: "📸",
            EmotionType.CONFIDENT: "💪"
        }
        return emoji_map.get(emotion_type, "📝")


class EmotionAnalyzer(DeepEmotionAnalyzer):
    """保持向后兼容的别名"""
    pass


def analyze_emotion(text: str, config: Optional[Dict] = None, 
                    history_moods: Optional[List[Dict]] = None) -> Dict:
    """
    便捷的情绪分析函数
    
    Args:
        text: 待分析的文本
        config: 可选配置
        history_moods: 可选历史情绪数据
        
    Returns:
        分析结果字典
    """
    analyzer = DeepEmotionAnalyzer(config)
    return analyzer.analyze(text, history_moods)


if __name__ == "__main__":
    analyzer = DeepEmotionAnalyzer()
    
    test_cases = [
        "今天项目答辩终于通过了，团队一起庆祝到很晚，真的太开心了！",
        "最近工作压力很大，deadline一个接一个，感觉越来越焦虑。",
        "和很久没见的老朋友聚会，回忆起了很多读书时的趣事。",
        "坚持跑步一个月了，今天第一次跑完了10公里，很有成就感！",
        "论文被导师表扬了，说我的研究很有价值，继续加油！"
    ]
    
    print("=" * 60)
    print("MoodScope 深度情绪分析引擎测试")
    print("=" * 60)
    
    for i, text in enumerate(test_cases, 1):
        print(f"\n【测试用例 {i}】")
        print(f"输入: {text}")
        result = analyzer.analyze(text)
        print(f"\n情绪: {result['emotion']} {result['emotion_emoji']}")
        print(f"极性: {result['polarity']} ({result['sentiment_score']})")
        print(f"关键词: {result['keywords']}")
        print(f"\n📝 摘要: {result['summary']}")
        print(f"\n🔍 深度发现: {result['cause_analysis']}")
        print(f"\n💌 为你喝彩: {result['suggestion']}")
        print("-" * 60)
