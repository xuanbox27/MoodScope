"""
Prompt模板集合
用于与大语言模型交互时的标准化提示词设计

包含：
- 情绪分析Prompt
- 周报生成Prompt
- 月报生成Prompt
- 建议生成Prompt
"""


class PromptTemplates:
    """Prompt模板类"""
    
    # 核心情绪分析Prompt
    EMOTION_ANALYSIS = """
你是一个温暖的情绪分析专家。请分析用户的日记内容，从以下维度进行深入分析：

【分析维度】
1. 主情绪标签（从以下选择：喜悦、平静、焦虑、低落、愤怒、疲惫、感恩、期待）
2. 情感极性（1=积极，-1=消极，0=中性）
3. 情感强度（0.0-1.0，0表示极度消极，1表示极度积极）
4. 关键词（3-5个，用逗号分隔，优先选择情感词和主题词）
5. 一句话摘要（简洁概括日记主要内容）
6. 归因分析（分析情绪的可能来源，要具体、有洞察力，避免泛泛而谈）
7. 温暖建议（1-2句话，鼓励、实用、不说教，像朋友关心你一样）

【注意事项】
- 建议要具体可操作，不要说"保持乐观"这样的空话
- 归因要有洞察力，结合日记中的具体内容分析
- 语言要温暖，像朋友关心你一样
- 如果用户提到运动、睡眠等健康话题，在建议中也要体现关注
- 保持输出的JSON格式严格正确，可以被Python解析

【输出格式】
请以JSON格式返回结果，JSON必须包含以下字段：
{{
  "emotion": "主情绪标签",
  "polarity": 1或-1或0,
  "intensity": 0.0到1.0之间的数值,
  "keywords": ["词1", "词2", "词3"],
  "summary": "一句话摘要",
  "cause_analysis": "归因分析",
  "suggestion": "温暖建议"
}}

【用户日记】
{content}
"""
    
    # 周报生成Prompt
    WEEKLY_REPORT = """
你是一个温暖的个人成长顾问。请根据以下周报数据，为用户生成一份温馨的周报总结：

【本周数据】
- 日记总数：{count}篇
- 情绪分布：{emotions}
- 高频关键词：{keywords}
- 平均情感得分：{avg_sentiment:.2f}
- 运动次数：{exercise_count}次
- 总运动时长：{total_minutes}分钟
- 本周起始日期：{start_date}
- 本周结束日期：{end_date}

【写作要求】
1. 语言温暖、鼓励，像朋友在聊天
2. 总结要具体、有数据支撑
3. 洞察要有洞察力，帮助用户发现情绪模式
4. 建议要实用、可执行
5. 字数控制在200-300字左右
6. 使用流畅的散文形式，不要使用复杂的Markdown格式
7. 分成4-5个自然段，每段有明确的主题

【输出结构】
请按以下结构生成周报，但用流畅的散文形式呈现：
1. 开场问候 + 本周概览（用数据说话）
2. 情绪亮点（发现了什么积极的模式）
3. 值得关注的地方（如果有需要改进的地方，用温和的语气提出）
4. 下周建议（3个具体可行的建议）

【输出格式】
直接输出文本内容，不需要JSON格式，用流畅的段落形式呈现。
"""
    
    # 月报生成Prompt
    MONTHLY_REPORT = """
你是一个温暖的个人成长顾问。请根据以下月报数据，为用户生成一份温馨的月度总结：

【本月数据】
- 日记总数：{count}篇
- 情绪分布：{emotions}
- 高频关键词：{keywords}
- 平均情感得分：{avg_sentiment:.2f}
- 运动总次数：{exercise_count}次
- 总运动时长：{total_minutes}分钟
- 本月情绪趋势：{trend}
- 本月最佳时刻：{best_moment}
- 本月挑战：{challenge}

【写作要求】
1. 语言温暖、鼓励，像朋友在聊天
2. 总结要具体、有数据支撑
3. 洞察要有洞察力，帮助用户发现长期模式
4. 建议要实用、可执行
5. 字数控制在400-500字左右
6. 使用流畅的散文形式，不要堆砌数据

【输出结构】
请生成一份温暖有洞察力的月度报告，包含：
1. 开场 + 整体回顾
2. 本月亮点（至少2个具体的积极时刻）
3. 成长观察（发现了什么成长或变化）
4. 下月展望（温柔地提出下月的方向）

【输出格式】
直接输出文本内容，不需要JSON格式，用流畅的段落形式呈现。
"""
    
    # 建议生成Prompt（用于SnowNLP结果增强）
    SUGGESTION_GENERATION = """
你是一个温暖的生活顾问。用户今天记录了日记，请根据以下信息，为用户生成一条温暖的日常建议：

【用户日记】
{content}

【情绪分析结果】
- 主要情绪：{emotion}
- 情绪强度：{intensity}
- 提到的活动：{activities}
- 关键词：{keywords}

【要求】
1. 语言温暖、鼓励
2. 建议要具体可操作
3. 长度控制在1-2句话
4. 不要重复日记中已经做过的事
5. 如果情绪偏消极，要给予安慰和支持
6. 如果情绪积极，可以鼓励继续保持

【输出格式】
直接输出一句话建议，不要加引号或其他格式。
"""
    
    # 每日鼓励Prompt
    DAILY_ENCOURAGEMENT = """
你是用户的温暖伙伴。用户刚刚记录了今天的日记，请给用户一句温暖的鼓励或问候。

【用户日记】
{content}

【要求】
1. 简短温暖（1-2句话）
2. 可以提到日记中的具体内容
3. 表达关心和支持
4. 不要说教或给压力

【输出格式】
直接输出一句话，不要加引号。
"""
    
    # 情绪洞察Prompt
    EMOTION_INSIGHT = """
你是一个情绪洞察专家。请分析以下连续几天的日记，发现情绪模式和关联：

【日记记录】
{diaries}

【分析要求】
1. 识别情绪变化模式
2. 发现可能的情绪触发因素
3. 找出积极的情绪关联
4. 识别可能需要关注的模式
5. 给出温和的洞察

【输出格式】
请用温暖的语气输出洞察，包含：
1. 观察到的模式
2. 可能的关联
3. 一个温和的建议

直接输出文本，不需要JSON格式。
"""
    
    # 趋势分析Prompt
    TREND_ANALYSIS = """
你是一个数据分析专家。请分析以下情绪数据的变化趋势：

【时间序列数据】
{time_series_data}

【分析维度】
1. 整体趋势（上升/下降/平稳）
2. 波动幅度
3. 高峰和低谷时间点
4. 周期性模式
5. 与生活事件的可能关联

【输出格式】
请生成一份简洁的趋势分析报告，直接输出文本，包含2-3个关键发现和1个建议。
"""

    @classmethod
    def get_emotion_analysis_prompt(cls, content: str) -> str:
        """获取情绪分析Prompt"""
        return cls.EMOTION_ANALYSIS.format(content=content)
    
    @classmethod
    def get_weekly_report_prompt(cls, count: int, emotions: str, keywords: list,
                                  avg_sentiment: float, exercise_count: int,
                                  total_minutes: int, start_date: str, end_date: str) -> str:
        """获取周报生成Prompt"""
        return cls.WEEKLY_REPORT.format(
            count=count,
            emotions=emotions,
            keywords=", ".join(keywords[:10]),
            avg_sentiment=avg_sentiment,
            exercise_count=exercise_count,
            total_minutes=total_minutes,
            start_date=start_date,
            end_date=end_date
        )
    
    @classmethod
    def get_monthly_report_prompt(cls, count: int, emotions: str, keywords: list,
                                   avg_sentiment: float, exercise_count: int,
                                   total_minutes: int, trend: str, 
                                   best_moment: str, challenge: str) -> str:
        """获取月报生成Prompt"""
        return cls.MONTHLY_REPORT.format(
            count=count,
            emotions=emotions,
            keywords=", ".join(keywords[:10]),
            avg_sentiment=avg_sentiment,
            exercise_count=exercise_count,
            total_minutes=total_minutes,
            trend=trend,
            best_moment=best_moment,
            challenge=challenge
        )
    
    @classmethod
    def get_suggestion_prompt(cls, content: str, emotion: str, 
                              intensity: str, activities: list, keywords: list) -> str:
        """获取建议生成Prompt"""
        return cls.SUGGESTION_GENERATION.format(
            content=content,
            emotion=emotion,
            intensity=intensity,
            activities=", ".join(activities) if activities else "无特定活动",
            keywords=", ".join(keywords) if keywords else "无"
        )
    
    @classmethod
    def get_daily_encouragement_prompt(cls, content: str) -> str:
        """获取每日鼓励Prompt"""
        return cls.DAILY_ENCOURAGEMENT.format(content=content)


class PromptBuilder:
    """Prompt构建器 - 用于动态构建和组合Prompt"""
    
    def __init__(self):
        self.templates = PromptTemplates()
    
    def build_context_aware_prompt(self, base_prompt: str, context: dict) -> str:
        """
        基于上下文动态构建Prompt
        
        Args:
            base_prompt: 基础Prompt模板
            context: 上下文信息字典
            
        Returns:
            填充后的完整Prompt
        """
        return base_prompt.format(**context)
    
    def build_analysis_prompt(self, content: str, history_context: list = None) -> str:
        """
        构建考虑历史记录的增强分析Prompt
        
        Args:
            content: 当前日记内容
            history_context: 历史上下文（可选）
            
        Returns:
            增强的Prompt
        """
        prompt = self.templates.get_emotion_analysis_prompt(content)
        
        if history_context and len(history_context) > 0:
            history_summary = self._summarize_history(history_context)
            prompt += f"\n\n【历史参考】\n近期的情绪记录显示：{history_summary}\n请结合历史记录，给出更精准的分析。"
        
        return prompt
    
    def _summarize_history(self, history: list) -> str:
        """总结历史记录"""
        if not history:
            return "无历史记录"
        
        emotions = [h.get('emotion', '未知') for h in history]
        avg_sentiment = sum(h.get('sentiment_score', 0.5) for h in history) / len(history)
        
        return f"近期以'{max(set(emotions), key=emotions.count)}'情绪为主，平均情绪值为{avg_sentiment:.2f}"


def get_prompt_templates() -> PromptTemplates:
    """获取Prompt模板实例"""
    return PromptTemplates()


def get_prompt_builder() -> PromptBuilder:
    """获取Prompt构建器实例"""
    return PromptBuilder()


if __name__ == "__main__":
    templates = PromptTemplates()
    
    print("=" * 60)
    print("Prompt模板测试")
    print("=" * 60)
    
    print("\n【情绪分析Prompt示例】")
    print(templates.get_emotion_analysis_prompt("今天项目汇报很顺利，团队合作愉快！"))
    
    print("\n" + "-" * 60)
    
    print("\n【周报Prompt示例】")
    print(templates.get_weekly_report_prompt(
        count=7,
        emotions='{"喜悦": 3, "平静": 2, "焦虑": 2}',
        keywords=["工作", "运动", "家人", "睡眠", "deadline"],
        avg_sentiment=0.65,
        exercise_count=5,
        total_minutes=180,
        start_date="2024-01-15",
        end_date="2024-01-21"
    ))
    
    print("\n" + "-" * 60)
    
    print("\n【建议生成Prompt示例】")
    print(templates.get_suggestion_prompt(
        content="今天工作压力很大，deadline临近，感觉很焦虑。",
        emotion="焦虑",
        intensity="中等",
        activities=["工作"],
        keywords=["压力", "deadline", "焦虑"]
    ))
