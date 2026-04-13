"""
报告生成器
自动生成周报、月报、年报
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import Counter


class ReportGenerator:
    """报告生成器类"""
    
    EMOTION_COLORS = {
        "喜悦": "#22C55E",
        "平静": "#808080",
        "焦虑": "#EF4444",
        "低落": "#3B82F6",
        "愤怒": "#F97316",
        "疲惫": "#A855F7",
        "感恩": "#EC4899",
        "期待": "#EAB308"
    }
    
    EMOTION_EMOJIS = {
        "喜悦": "☀️",
        "平静": "⛅",
        "焦虑": "🌧️",
        "低落": "🌧️",
        "愤怒": "⚡",
        "疲惫": "💤",
        "感恩": "💖",
        "期待": "🎉"
    }
    
    def __init__(self, db_manager=None):
        self.db = db_manager
    
    def set_database(self, db_manager):
        """设置数据库管理器"""
        self.db = db_manager
    
    def generate_weekly_report(self, stats_data: Dict = None) -> Dict:
        """
        生成周报
        
        Args:
            stats_data: 预处理的统计数据，如果为None则从数据库获取
            
        Returns:
            周报数据字典
        """
        if stats_data is None and self.db:
            stats_data = self.db.get_weekly_stats()
        
        if not stats_data:
            return self._empty_report("周报")
        
        emotions = stats_data.get('emotions', {})
        keywords = stats_data.get('keywords', [])
        avg_sentiment = stats_data.get('avg_sentiment', 0.5)
        total_entries = stats_data.get('total_entries', 0)
        
        dominant_emotion = max(emotions, key=emotions.get) if emotions else "平静"
        dominant_count = emotions.get(dominant_emotion, 0)
        
        positive_count = sum(count for e, count in emotions.items() 
                           if e in ["喜悦", "平静", "感恩", "期待"])
        negative_count = sum(count for e, count in emotions.items() 
                           if e in ["焦虑", "低落", "愤怒", "疲惫"])
        
        insight = self._generate_weekly_insight(
            emotions, keywords, avg_sentiment, positive_count, negative_count
        )
        
        suggestions = self._generate_weekly_suggestions(
            emotions, keywords, avg_sentiment
        )
        
        return {
            "type": "weekly",
            "title": f"第{datetime.now().isocalendar()[1]}周",
            "period": {
                "start": (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"),
                "end": datetime.now().strftime("%Y-%m-%d")
            },
            "summary": {
                "total_entries": total_entries,
                "dominant_emotion": dominant_emotion,
                "dominant_count": dominant_count,
                "avg_sentiment": round(avg_sentiment, 2),
                "positive_days": positive_count,
                "negative_days": negative_count
            },
            "emotions": {
                "distribution": emotions,
                "percentages": self._calculate_percentages(emotions),
                "colors": {e: self.EMOTION_COLORS.get(e, "#808080") for e in emotions},
                "emojis": {e: self.EMOTION_EMOJIS.get(e, "📝") for e in emotions}
            },
            "keywords": keywords[:10],
            "insight": insight,
            "suggestions": suggestions,
            "generated_at": datetime.now().isoformat()
        }
    
    def generate_monthly_report(self, year: int, month: int, 
                                 stats_data: Dict = None) -> Dict:
        """
        生成月报
        
        Args:
            year: 年份
            month: 月份
            stats_data: 预处理的统计数据
            
        Returns:
            月报数据字典
        """
        if stats_data is None and self.db:
            stats_data = self.db.get_monthly_stats(year, month)
        
        if not stats_data:
            return self._empty_report("月报", f"{year}年{month}月")
        
        emotions = stats_data.get('emotions', {})
        avg_sentiment = stats_data.get('avg_sentiment', 0.5)
        total_entries = stats_data.get('total_entries', 0)
        
        dominant_emotion = max(emotions, key=emotions.get) if emotions else "平静"
        
        trend = self._analyze_monthly_trend(year, month)
        
        insight = self._generate_monthly_insight(
            emotions, avg_sentiment, total_entries, trend
        )
        
        suggestions = self._generate_monthly_suggestions(emotions, trend)
        
        return {
            "type": "monthly",
            "title": f"{year}年{month}月",
            "period": {
                "year": year,
                "month": month,
                "start": f"{year}-{month:02d}-01",
                "end": f"{year}-{month:02d}-28"
            },
            "summary": {
                "total_entries": total_entries,
                "dominant_emotion": dominant_emotion,
                "avg_sentiment": round(avg_sentiment, 2),
                "trend": trend
            },
            "emotions": {
                "distribution": emotions,
                "percentages": self._calculate_percentages(emotions),
                "colors": {e: self.EMOTION_COLORS.get(e, "#808080") for e in emotions},
                "emojis": {e: self.EMOTION_EMOJIS.get(e, "📝") for e in emotions}
            },
            "insight": insight,
            "suggestions": suggestions,
            "generated_at": datetime.now().isoformat()
        }
    
    def generate_yearly_report(self, year: int, entries: List[Dict] = None) -> Dict:
        """
        生成年报
        
        Args:
            year: 年份
            entries: 日记条目列表
            
        Returns:
            年报数据字典
        """
        if entries is None and self.db:
            entries = self.db.get_entries(
                start_date=f"{year}-01-01",
                end_date=f"{year}-12-31"
            )
        
        if not entries:
            return self._empty_report("年报", f"{year}年")
        
        emotions = [e.get('emotion', '平静') for e in entries]
        emotion_counts = Counter(emotions)
        
        sentiments = [e.get('sentiment_score', 0.5) for e in entries]
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.5
        
        all_keywords = []
        for e in entries:
            keywords = e.get('keywords', [])
            if isinstance(keywords, str):
                keywords = json.loads(keywords)
            all_keywords.extend(keywords)
        
        keyword_counts = Counter(all_keywords)
        top_keywords = [kw for kw, _ in keyword_counts.most_common(15)]
        
        monthly_data = self._aggregate_monthly(entries, year)
        
        best_month = max(monthly_data, key=lambda m: monthly_data[m].get('avg_sentiment', 0))
        challenging_month = min(monthly_data, key=lambda m: monthly_data[m].get('avg_sentiment', 1))
        
        highlights = self._generate_yearly_highlights(entries, emotion_counts)
        
        return {
            "type": "yearly",
            "title": f"{year}年",
            "period": {
                "year": year,
                "start": f"{year}-01-01",
                "end": f"{year}-12-31"
            },
            "summary": {
                "total_entries": len(entries),
                "dominant_emotion": emotion_counts.most_common(1)[0][0] if emotion_counts else "平静",
                "avg_sentiment": round(avg_sentiment, 2),
                "writing_days": len(set(e.get('date', '')[:10] for e in entries))
            },
            "emotions": {
                "distribution": dict(emotion_counts),
                "percentages": self._calculate_percentages(dict(emotion_counts)),
                "colors": {e: self.EMOTION_COLORS.get(e, "#808080") for e in emotion_counts},
                "emojis": {e: self.EMOTION_EMOJIS.get(e, "📝") for e in emotion_counts}
            },
            "keywords": top_keywords,
            "monthly_data": monthly_data,
            "highlights": highlights,
            "best_month": {
                "month": best_month,
                "sentiment": round(monthly_data[best_month].get('avg_sentiment', 0), 2)
            },
            "challenging_month": {
                "month": challenging_month,
                "sentiment": round(monthly_data[challenging_month].get('avg_sentiment', 0), 2)
            },
            "generated_at": datetime.now().isoformat()
        }
    
    def _generate_weekly_insight(self, emotions: Dict, keywords: List[str],
                                  avg_sentiment: float, positive_count: int,
                                  negative_count: int) -> str:
        """生成周洞察"""
        insights = []
        
        dominant = max(emotions, key=emotions.get) if emotions else "平静"
        dominant_pct = emotions.get(dominant, 0) / sum(emotions.values()) * 100 if emotions else 0
        
        if dominant in ["喜悦", "平静", "感恩", "期待"]:
            insights.append(f"本周你以『{dominant}』情绪为主，占{dominant_pct:.0f}%")
        elif dominant in ["焦虑", "低落"]:
            insights.append(f"本周『{dominant}』情绪较多，建议适当放松")
        
        if avg_sentiment > 0.6:
            insights.append("整体情绪偏积极，继续保持！")
        elif avg_sentiment < 0.4:
            insights.append("整体情绪偏低落，要对自己好一点")
        
        if keywords:
            top_kw = keywords[:3]
            insights.append(f"高频话题：{'、'.join(top_kw)}")
        
        if positive_count > negative_count:
            insights.append("积极情绪多于消极情绪，是美好的一周！")
        
        return "。".join(insights)
    
    def _generate_weekly_suggestions(self, emotions: Dict, 
                                      keywords: List[str], avg_sentiment: float) -> List[str]:
        """生成周建议"""
        suggestions = []
        
        dominant = max(emotions, key=emotions.get) if emotions else "平静"
        
        if avg_sentiment < 0.5:
            suggestions.append("这周辛苦了，记得多休息，适当运动有助于改善情绪")
        
        if "焦虑" in emotions and emotions["焦虑"] > 1:
            suggestions.append("焦虑情绪较多，可以尝试冥想或深呼吸放松")
        
        if "运动" not in str(keywords):
            suggestions.append("本周没有运动记录，试试每天散步10分钟？")
        
        if "阅读" not in str(keywords):
            suggestions.append("可以尝试阅读一些轻松的书籍，换个心情")
        
        return suggestions[:3]
    
    def _generate_monthly_insight(self, emotions: Dict, avg_sentiment: float,
                                   total_entries: int, trend: str) -> str:
        """生成月洞察"""
        insights = []
        
        insights.append(f"本月你记录了{total_entries}篇日记")
        
        dominant = max(emotions, key=emotions.get) if emotions else "平静"
        insights.append(f"主要情绪是『{dominant}』")
        
        if trend == "up":
            insights.append("情绪呈现上升趋势，在变好！")
        elif trend == "down":
            insights.append("情绪有些波动，关注一下自己的状态")
        else:
            insights.append("情绪保持稳定")
        
        return "。".join(insights)
    
    def _generate_monthly_suggestions(self, emotions: Dict, trend: str) -> List[str]:
        """生成月建议"""
        suggestions = []
        
        dominant = max(emotions, key=emotions.get) if emotions else "平静"
        
        if dominant in ["焦虑", "低落"]:
            suggestions.append("这个月情绪有些低落，下个月可以多关注自己的感受")
        
        if trend == "down":
            suggestions.append("情绪有些波动，试试建立固定的日记习惯")
        
        suggestions.append("保持记录的习惯，这是了解自己的好方式")
        
        return suggestions[:3]
    
    def _analyze_monthly_trend(self, year: int, month: int) -> str:
        """分析月度趋势"""
        if not self.db:
            return "stable"
        
        current_data = self.db.get_sentiment_trend(30)
        
        if len(current_data) < 2:
            return "stable"
        
        first_half = [d['avg_score'] for d in current_data[:len(current_data)//2]]
        second_half = [d['avg_score'] for d in current_data[len(current_data)//2:]]
        
        first_avg = sum(first_half) / len(first_half) if first_half else 0.5
        second_avg = sum(second_half) / len(second_half) if second_half else 0.5
        
        diff = second_avg - first_avg
        
        if diff > 0.1:
            return "up"
        elif diff < -0.1:
            return "down"
        else:
            return "stable"
    
    def _aggregate_monthly(self, entries: List[Dict], year: int) -> Dict:
        """聚合月度数据"""
        monthly = {}
        
        for entry in entries:
            date = entry.get('date', '')
            if date.startswith(str(year)):
                month = int(date.split('-')[1])
                
                if month not in monthly:
                    monthly[month] = {
                        'entries': 0,
                        'sentiments': [],
                        'emotions': Counter()
                    }
                
                monthly[month]['entries'] += 1
                monthly[month]['sentiments'].append(entry.get('sentiment_score', 0.5))
                monthly[month]['emotions'][entry.get('emotion', '平静')] += 1
        
        for month in monthly:
            sentiments = monthly[month]['sentiments']
            monthly[month]['avg_sentiment'] = sum(sentiments) / len(sentiments) if sentiments else 0.5
            del monthly[month]['sentiments']
        
        return monthly
    
    def _generate_yearly_highlights(self, entries: List[Dict], 
                                     emotion_counts: Counter) -> List[str]:
        """生成年度亮点"""
        highlights = []
        
        joy_count = emotion_counts.get("喜悦", 0)
        if joy_count >= 5:
            highlights.append(f"有{joy_count}天心情很愉悦")
        
        calm_count = emotion_counts.get("平静", 0)
        if calm_count >= 10:
            highlights.append(f"度过了{calm_count}天平静的时光")
        
        grateful_count = emotion_counts.get("感恩", 0)
        if grateful_count >= 3:
            highlights.append(f"表达了{grateful_count}次感恩之心")
        
        if len(entries) >= 30:
            highlights.append(f"全年坚持记录{len(entries)}篇日记")
        elif len(entries) >= 10:
            highlights.append(f"全年记录了{len(entries)}篇日记")
        
        return highlights
    
    def _calculate_percentages(self, distribution: Dict) -> Dict:
        """计算百分比"""
        total = sum(distribution.values())
        if total == 0:
            return {}
        
        return {k: round(v / total * 100, 1) for k, v in distribution.items()}
    
    def _empty_report(self, report_type: str, period: str = None) -> Dict:
        """生成空报告"""
        return {
            "type": report_type.lower(),
            "title": f"{period or ''} {report_type}",
            "error": "数据不足，无法生成报告",
            "suggestion": "继续记录日记后会生成详细的报告",
            "generated_at": datetime.now().isoformat()
        }
    
    def format_report_as_text(self, report: Dict) -> str:
        """将报告格式化为纯文本"""
        lines = []
        
        lines.append(f"{'='*40}")
        lines.append(f"  {report.get('title', '报告')}")
        lines.append(f"{'='*40}\n")
        
        if 'summary' in report:
            summary = report['summary']
            lines.append("📊 本周概览")
            lines.append(f"  日记总数: {summary.get('total_entries', 0)}篇")
            lines.append(f"  主要情绪: {summary.get('dominant_emotion', '未知')}")
            lines.append(f"  平均情绪: {summary.get('avg_sentiment', 0)}")
            lines.append("")
        
        if 'emotions' in report:
            emotions = report['emotions']
            distribution = emotions.get('distribution', {})
            if distribution:
                lines.append("🎭 情绪分布")
                for emotion, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
                    pct = emotions.get('percentages', {}).get(emotion, 0)
                    emoji = emotions.get('emojis', {}).get(emotion, '')
                    lines.append(f"  {emoji} {emotion}: {count}次 ({pct}%)")
                lines.append("")
        
        if 'keywords' in report and report['keywords']:
            lines.append("🔑 高频关键词")
            lines.append(f"  {' · '.join(report['keywords'][:10])}")
            lines.append("")
        
        if 'insight' in report:
            lines.append("💡 AI洞察")
            lines.append(f"  {report['insight']}")
            lines.append("")
        
        if 'suggestions' in report and report['suggestions']:
            lines.append("📝 建议")
            for i, suggestion in enumerate(report['suggestions'], 1):
                lines.append(f"  {i}. {suggestion}")
            lines.append("")
        
        lines.append(f"{'='*40}")
        lines.append(f"  生成时间: {report.get('generated_at', '')}")
        lines.append(f"{'='*40}")
        
        return "\n".join(lines)


def get_report_generator(db_manager=None) -> ReportGenerator:
    """获取报告生成器实例"""
    generator = ReportGenerator()
    if db_manager:
        generator.set_database(db_manager)
    return generator


if __name__ == "__main__":
    from data.database import get_database
    
    db = get_database()
    generator = get_report_generator(db)
    
    print("=" * 50)
    print("测试周报生成")
    print("=" * 50)
    
    weekly = generator.generate_weekly_report()
    print(generator.format_report_as_text(weekly))
