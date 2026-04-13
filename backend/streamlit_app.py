"""
Streamlit快速原型 - 完整版
包含情绪日历、趋势图、周报等可视化功能
"""

import streamlit as st
import requests
import pandas as pd
import json
from datetime import datetime, timedelta
import calendar

API_BASE = "http://localhost:5000/api"

st.set_page_config(page_title="心情拍立得", page_icon="🌤️", layout="wide")


def analyze_diary(content):
    """调用API分析日记"""
    try:
        response = requests.post(f"{API_BASE}/analyze", json={"content": content})
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API错误: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("无法连接到后端服务，请确保Flask服务已启动 (python api/app.py)")
        return None


def get_entries(limit=30):
    """获取日记列表"""
    try:
        response = requests.get(f"{API_BASE}/entries", params={"limit": limit})
        if response.status_code == 200:
            return response.json().get('data', [])
        return []
    except:
        return []


def get_weekly_stats():
    """获取周统计"""
    try:
        response = requests.get(f"{API_BASE}/stats/weekly")
        if response.status_code == 200:
            return response.json().get('data', {})
        return {}
    except:
        return {}


def get_heatmap_data(year, month):
    """获取热力图数据"""
    try:
        response = requests.get(f"{API_BASE}/stats/heatmap", params={"year": year, "month": month})
        if response.status_code == 200:
            return response.json().get('data', {}).get('days', [])
        return []
    except:
        return []


def get_trend_data(days=30):
    """获取趋势数据"""
    try:
        response = requests.get(f"{API_BASE}/stats/trend", params={"days": days})
        if response.status_code == 200:
            return response.json().get('data', [])
        return []
    except:
        return []


def render_calendar_heatmap(days_data, year, month):
    """渲染日历热力图"""
    st.subheader(f"{year}年{month}月 情绪日历")
    
    cal = calendar.monthcalendar(year, month)
    
    days_in_month = calendar.monthrange(year, month)[1]
    
    colors = {
        "喜悦": "#22C55E",
        "平静": "#808080",
        "焦虑": "#EF4444",
        "低落": "#3B82F6",
        "愤怒": "#F97316",
        "疲惫": "#A855F7",
        "感恩": "#EC4899",
        "期待": "#EAB308"
    }
    
    day_map = {d['date'].split('-')[2]: d for d in days_data if d.get('date')}
    
    cols = st.columns(7)
    weekday_names = ['一', '二', '三', '四', '五', '六', '日']
    for i, name in enumerate(weekday_names):
        cols[i].write(f"**{name}**")
    
    for week in cal:
        cols = st.columns(7)
        for i, day in enumerate(week):
            if day == 0:
                cols[i].write("")
            else:
                date_str = f"{day:02d}"
                if date_str in day_map:
                    day_data = day_map[date_str]
                    emotion = day_data.get('emotion', '无记录')
                    score = day_data.get('score', 0)
                    color = day_map[date_str].get('color', '#E5E7EB')
                    
                    emoji = "☀️" if emotion == "喜悦" else \
                            "⛅" if emotion == "平静" else \
                            "🌧️" if emotion in ["焦虑", "低落"] else \
                            "📝" if emotion == "无记录" else "😊"
                    
                    cols[i].markdown(
                        f"""
                        <div style="
                            background-color: {color};
                            padding: 8px;
                            border-radius: 8px;
                            text-align: center;
                            color: white;
                            font-size: 12px;
                        ">
                            <div style="font-size: 16px;">{day}</div>
                            <div>{emoji}</div>
                            <div>{emotion}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                else:
                    cols[i].markdown(
                        f"""
                        <div style="
                            background-color: #E5E7EB;
                            padding: 8px;
                            border-radius: 8px;
                            text-align: center;
                            color: #9CA3AF;
                            font-size: 12px;
                        ">
                            <div style="font-size: 16px;">{day}</div>
                            <div>—</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )


def render_sentiment_trend(trend_data):
    """渲染情绪趋势图"""
    st.subheader("情绪趋势")
    
    if not trend_data:
        st.info("数据不足，继续记录日记后会显示趋势图")
        return
    
    df = pd.DataFrame(trend_data)
    
    if 'avg_score' in df.columns and 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.line_chart(df.set_index('date')['avg_score'])
        with col2:
            avg = df['avg_score'].mean()
            st.metric("平均情绪", f"{avg:.2f}")
            max_val = df['avg_score'].max()
            min_val = df['avg_score'].min()
            st.metric("最高/最低", f"{max_val:.2f}/{min_val:.2f}")


def render_emotion_distribution(emotions):
    """渲染情绪分布图"""
    st.subheader("情绪分布")
    
    if not emotions:
        st.info("还没有情绪数据")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        df = pd.DataFrame(list(emotions.items()), columns=['情绪', '次数'])
        st.bar_chart(df.set_index('情绪'))
    
    with col2:
        for emotion, count in sorted(emotions.items(), key=lambda x: x[1], reverse=True):
            emoji = "☀️" if emotion == "喜悦" else \
                    "⛅" if emotion == "平静" else \
                    "🌧️" if emotion in ["焦虑", "低落"] else \
                    "💤" if emotion == "疲惫" else \
                    "💖" if emotion == "感恩" else "😊"
            st.write(f"{emoji} {emotion}: {count}次")


def render_weekly_report(stats):
    """渲染周报"""
    st.subheader("📊 本周洞察")
    
    if not stats:
        st.info("本周还没有日记记录")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("日记数", stats.get('total_entries', 0))
    with col2:
        avg = stats.get('avg_sentiment', 0)
        st.metric("平均情绪", f"{avg:.2f}")
    with col3:
        st.metric("运动次数", stats.get('exercise_count', 0))
    with col4:
        st.metric("运动时长(分钟)", stats.get('total_exercise_minutes', 0))
    
    if stats.get('insight'):
        st.info(f"💡 {stats['insight']}")
    
    if stats.get('keywords'):
        st.write("**🔑 高频关键词**: " + " · ".join(stats['keywords'][:8]))


def render_entry_card(entry):
    """渲染日记卡片"""
    emoji = entry.get('emotion_emoji', '📝')
    color = entry.get('emotion_color', '#808080')
    
    st.markdown(
        f"""
        <div style="
            border-left: 4px solid {color};
            padding: 12px;
            margin: 8px 0;
            background-color: #F9FAFB;
            border-radius: 0 8px 8px 0;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-size: 24px;">{emoji}</span>
                <span style="color: #6B7280; font-size: 12px;">{entry.get('date', '')}</span>
            </div>
            <div style="margin-top: 8px; font-size: 14px;">
                {entry.get('content', '')[:200]}{'...' if len(entry.get('content', '')) > 200 else ''}
            </div>
            {f"<div style='margin-top: 8px; color: #6B7280; font-size: 12px;'>💡 {entry.get('suggestion', '')}</div>" if entry.get('suggestion') else ""}
        </div>
        """,
        unsafe_allow_html=True
    )


def main():
    st.title("🌤️ 心情拍立得")
    st.markdown("*智能情绪日记助手*")
    
    tab1, tab2, tab3, tab4 = st.tabs(["📝 写日记", "📖 日记列表", "📊 数据统计", "📅 月历"])
    
    with tab1:
        st.subheader("记录今天的心情")
        
        content = st.text_area(
            "今天发生了什么？",
            height=150,
            placeholder="在这里写下你的想法、感受或今天发生的事..."
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            submitted = st.button("✨ 保存日记", type="primary")
        
        if submitted and content:
            with st.spinner("正在分析你的情绪..."):
                result = analyze_diary(content)
            
            if result and result.get('success'):
                st.success("日记保存成功！")
                
                data = result['data']
                
                st.divider()
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("情绪", f"{data['emotion']} {data.get('emotion_emoji', '')}")
                with col2:
                    sentiment_label = "积极" if data['polarity'] == 1 else ("消极" if data['polarity'] == -1 else "中性")
                    st.metric("情感极性", sentiment_label)
                with col3:
                    st.metric("情感分数", f"{data['sentiment_score']:.2f}")
                with col4:
                    st.metric("字数", data['word_count'])
                
                st.info(f"💡 {data['cause_analysis']}")
                
                st.success(f"💌 {data['suggestion']}")
                
                if data.get('keywords'):
                    st.write("**关键词**: " + " ".join([f"`{kw}`" for kw in data['keywords']]))
    
    with tab2:
        st.subheader("我的日记")
        
        entries = get_entries(50)
        
        if entries:
            for entry in entries:
                render_entry_card(entry)
        else:
            st.info("还没有日记，开始记录你的第一篇吧！")
    
    with tab3:
        st.subheader("数据统计")
        
        stats = get_weekly_stats()
        trend_data = get_trend_data(30)
        
        col_left, col_right = st.columns([2, 1])
        
        with col_left:
            render_weekly_report(stats)
        with col_right:
            if stats and stats.get('emotions'):
                render_emotion_distribution(stats['emotions'])
        
        st.divider()
        
        render_sentiment_trend(trend_data)
    
    with tab4:
        now = datetime.now()
        year = st.number_input("选择年份", min_value=2020, max_value=2030, value=now.year)
        month = st.number_input("选择月份", min_value=1, max_value=12, value=now.month)
        
        heatmap_data = get_heatmap_data(year, month)
        
        if heatmap_data:
            render_calendar_heatmap(heatmap_data, year, month)
        else:
            st.info(f"{year}年{month}月还没有数据")
    
    st.divider()
    st.caption("Powered by SnowNLP + Flask + Streamlit")


if __name__ == "__main__":
    main()
