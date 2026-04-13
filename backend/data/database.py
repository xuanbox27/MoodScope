"""
数据库操作封装
提供日记和运动记录的CRUD操作
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from contextlib import contextmanager
import os


def get_database_path(username: str) -> str:
    """根据用户名获取数据库路径"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_dir = os.path.join(base_dir, 'data')
    os.makedirs(db_dir, exist_ok=True)
    return os.path.join(db_dir, f'diary_{username}.db')


class DatabaseManager:
    """数据库管理类"""
    
    _instances = {}
    
    def __init__(self, db_path: str = "data/diary.db"):
        self.db_path = db_path
        self._ensure_db_exists()
    
    @classmethod
    def for_user(cls, username: str) -> 'DatabaseManager':
        """获取指定用户的数据库实例（单例模式）"""
        if username not in cls._instances:
            db_path = get_database_path(username)
            cls._instances[username] = cls(db_path)
        return cls._instances[username]
    
    def _ensure_db_exists(self):
        """确保数据库和表存在"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # 直接执行schema初始化
        schema_sql = """
        PRAGMA foreign_keys = ON;
        
        CREATE TABLE IF NOT EXISTS diary_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            photo_path TEXT,
            date TEXT NOT NULL,
            emotion TEXT DEFAULT '平静',
            polarity INTEGER DEFAULT 0,
            sentiment_score REAL DEFAULT 0.5,
            keywords TEXT,
            summary TEXT,
            cause_analysis TEXT,
            suggestion TEXT,
            emotion_color TEXT DEFAULT '#808080',
            emotion_emoji TEXT DEFAULT '📝',
            word_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_id INTEGER,
            exercise_type TEXT NOT NULL,
            duration_minutes INTEGER DEFAULT 0,
            calories REAL DEFAULT 0,
            date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (entry_id) REFERENCES diary_entries(id) ON DELETE SET NULL
        );
        
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            color TEXT DEFAULT '#808080',
            icon TEXT DEFAULT '📌',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_entries_date ON diary_entries(date);
        CREATE INDEX IF NOT EXISTS idx_entries_emotion ON diary_entries(emotion);
        CREATE INDEX IF NOT EXISTS idx_entries_updated ON diary_entries(updated_at DESC);
        CREATE INDEX IF NOT EXISTS idx_exercises_date ON exercises(date);
        
        CREATE TABLE IF NOT EXISTS menstrual_cycles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            period_start TEXT NOT NULL,
            period_end TEXT,
            cycle_length INTEGER DEFAULT 28,
            flow_intensity TEXT DEFAULT 'normal',
            symptoms TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS menstrual_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            prediction_date TEXT NOT NULL,
            prediction_type TEXT NOT NULL,
            confidence REAL DEFAULT 0.0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_menstrual_user_date ON menstrual_cycles(user_id, period_start);
        CREATE INDEX IF NOT EXISTS idx_predictions_user_date ON menstrual_predictions(user_id, prediction_date);
        """
        
        conn = sqlite3.connect(self.db_path)
        try:
            conn.executescript(schema_sql)
        finally:
            conn.close()
    
    @contextmanager
    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def init_schema(self):
        """初始化数据库Schema"""
        schema_sql = """
        PRAGMA foreign_keys = ON;
        
        CREATE TABLE IF NOT EXISTS diary_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            photo_path TEXT,
            date TEXT NOT NULL,
            emotion TEXT DEFAULT '平静',
            polarity INTEGER DEFAULT 0,
            sentiment_score REAL DEFAULT 0.5,
            keywords TEXT,
            summary TEXT,
            cause_analysis TEXT,
            suggestion TEXT,
            emotion_color TEXT DEFAULT '#808080',
            emotion_emoji TEXT DEFAULT '📝',
            word_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_id INTEGER,
            exercise_type TEXT NOT NULL,
            duration_minutes INTEGER DEFAULT 0,
            calories REAL DEFAULT 0,
            date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (entry_id) REFERENCES diary_entries(id) ON DELETE SET NULL
        );
        
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            color TEXT DEFAULT '#808080',
            icon TEXT DEFAULT '📌',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_entries_date ON diary_entries(date);
        CREATE INDEX IF NOT EXISTS idx_entries_emotion ON diary_entries(emotion);
        CREATE INDEX IF NOT EXISTS idx_entries_updated ON diary_entries(updated_at DESC);
        CREATE INDEX IF NOT EXISTS idx_exercises_date ON exercises(date);
        """
        
        with self.get_connection() as conn:
            conn.executescript(schema_sql)
    
    # ==================== 日记 CRUD ====================
    
    def add_entry(self, entry_data: Dict) -> int:
        """添加日记条目"""
        sql = """
        INSERT INTO diary_entries (
            content, photo_path, date, emotion, polarity, sentiment_score,
            keywords, summary, cause_analysis, suggestion,
            emotion_color, emotion_emoji, word_count, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        now = datetime.now().isoformat()
        params = (
            entry_data.get('content'),
            entry_data.get('photo_path'),
            entry_data.get('date', datetime.now().strftime("%Y-%m-%d")),
            entry_data.get('emotion', '平静'),
            entry_data.get('polarity', 0),
            entry_data.get('sentiment_score', 0.5),
            json.dumps(entry_data.get('keywords', []), ensure_ascii=False),
            entry_data.get('summary', ''),
            entry_data.get('cause_analysis', ''),
            entry_data.get('suggestion', ''),
            entry_data.get('emotion_color', '#808080'),
            entry_data.get('emotion_emoji', '📝'),
            entry_data.get('word_count', 0),
            now
        )
        
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            return cursor.lastrowid
    
    def get_entry(self, entry_id: int) -> Optional[Dict]:
        """获取单条日记"""
        sql = "SELECT * FROM diary_entries WHERE id = ?"
        
        with self.get_connection() as conn:
            row = conn.execute(sql, (entry_id,)).fetchone()
            return dict(row) if row else None
    
    def get_entries(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        emotion: Optional[str] = None,
        limit: int = 30,
        offset: int = 0
    ) -> List[Dict]:
        """获取日记列表"""
        conditions = []
        params = []
        
        if start_date:
            conditions.append("date >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date <= ?")
            params.append(end_date)
        
        if emotion:
            conditions.append("emotion = ?")
            params.append(emotion)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        sql = f"""
        SELECT * FROM diary_entries 
        WHERE {where_clause}
        ORDER BY date DESC, created_at DESC
        LIMIT ? OFFSET ?
        """
        
        params.extend([limit, offset])
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(row) for row in rows]
    
    def update_entry(self, entry_id: int, update_data: Dict) -> bool:
        """更新日记"""
        if not update_data:
            return False
        
        now = datetime.now().isoformat()
        update_data['updated_at'] = now
        
        fields = []
        params = []
        
        for key, value in update_data.items():
            if key in ['content', 'photo_path', 'date', 'emotion', 'polarity',
                      'sentiment_score', 'keywords', 'summary', 'cause_analysis',
                      'suggestion', 'emotion_color', 'emotion_emoji', 'word_count',
                      'updated_at']:
                fields.append(f"{key} = ?")
                if key == 'keywords' and isinstance(value, list):
                    params.append(json.dumps(value, ensure_ascii=False))
                else:
                    params.append(value)
        
        if not fields:
            return False
        
        params.append(entry_id)
        sql = f"UPDATE diary_entries SET {', '.join(fields)} WHERE id = ?"
        
        with self.get_connection() as conn:
            conn.execute(sql, params)
            return True
    
    def delete_entry(self, entry_id: int) -> bool:
        """删除日记"""
        sql = "DELETE FROM diary_entries WHERE id = ?"
        
        with self.get_connection() as conn:
            cursor = conn.execute(sql, (entry_id,))
            return cursor.rowcount > 0
    
    def get_entry_count(self) -> int:
        """获取日记总数"""
        with self.get_connection() as conn:
            return conn.execute("SELECT COUNT(*) FROM diary_entries").fetchone()[0]
    
    # ==================== 统计功能 ====================
    
    def get_emotion_distribution(self, start_date: Optional[str] = None, 
                                  end_date: Optional[str] = None) -> Dict[str, int]:
        """获取情绪分布统计"""
        conditions = []
        params = []
        
        if start_date:
            conditions.append("date >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        sql = f"""
        SELECT emotion, COUNT(*) as count 
        FROM diary_entries 
        WHERE {where_clause}
        GROUP BY emotion
        """
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()
            return {row['emotion']: row['count'] for row in rows}
    
    def get_weekly_stats(self) -> Dict:
        """获取周统计数据"""
        sql = """
        SELECT 
            emotion, 
            COUNT(*) as count 
        FROM diary_entries 
        WHERE date >= date('now', '-7 days')
        GROUP BY emotion
        """
        
        with self.get_connection() as conn:
            rows = conn.execute(sql).fetchall()
            emotions = {row['emotion']: row['count'] for row in rows}
        
        avg_sql = """
        SELECT AVG(sentiment_score) as avg_sentiment 
        FROM diary_entries 
        WHERE date >= date('now', '-7 days')
        """
        
        with self.get_connection() as conn:
            avg_sentiment = conn.execute(avg_sql).fetchone()[0] or 0.5
        
        keyword_sql = """
        SELECT keywords FROM diary_entries WHERE date >= date('now', '-7 days')
        """
        
        all_keywords = []
        with self.get_connection() as conn:
            rows = conn.execute(keyword_sql).fetchall()
            for row in rows:
                if row['keywords']:
                    all_keywords.extend(json.loads(row['keywords']))
        
        keyword_counts = {}
        for kw in all_keywords:
            keyword_counts[kw] = keyword_counts.get(kw, 0) + 1
        
        top_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "period": {
                "start": datetime.now().strftime("%Y-%m-%d"),
                "end": datetime.now().strftime("%Y-%m-%d")
            },
            "emotions": emotions,
            "keywords": [kw for kw, _ in top_keywords],
            "avg_sentiment": round(avg_sentiment, 3),
            "total_entries": sum(emotions.values())
        }
    
    def get_monthly_stats(self, year: int, month: int) -> Dict:
        """获取月统计数据"""
        start_date = f"{year}-{month:02d}-01"
        end_date = f"{year}-{month:02d}-31"
        
        sql = """
        SELECT emotion, COUNT(*) as count 
        FROM diary_entries 
        WHERE date >= ? AND date <= ?
        GROUP BY emotion
        """
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, (start_date, end_date)).fetchall()
            emotions = {row['emotion']: row['count'] for row in rows}
        
        avg_sql = """
        SELECT AVG(sentiment_score) as avg_sentiment 
        FROM diary_entries 
        WHERE date >= ? AND date <= ?
        """
        
        with self.get_connection() as conn:
            avg_sentiment = conn.execute(avg_sql, (start_date, end_date)).fetchone()[0] or 0.5
        
        return {
            "year": year,
            "month": month,
            "emotions": emotions,
            "avg_sentiment": round(avg_sentiment, 3),
            "total_entries": sum(emotions.values())
        }
    
    def get_heatmap_data(self, year: int, month: int) -> List[Dict]:
        """获取热力图数据"""
        start_date = f"{year}-{month:02d}-01"
        end_date = f"{year}-{month:02d}-31"
        
        sql = """
        SELECT date, emotion, sentiment_score, emotion_color 
        FROM diary_entries 
        WHERE date >= ? AND date <= ?
        ORDER BY date
        """
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, (start_date, end_date)).fetchall()
            
            entry_map = {row['date']: row for row in rows}
            
            import calendar
            days_in_month = calendar.monthrange(year, month)[1]
            
            result = []
            for day in range(1, days_in_month + 1):
                date_str = f"{year}-{month:02d}-{day:02d}"
                
                if date_str in entry_map:
                    row = entry_map[date_str]
                    result.append({
                        "date": date_str,
                        "emotion": row['emotion'],
                        "score": row['sentiment_score'],
                        "color": row['emotion_color']
                    })
                else:
                    result.append({
                        "date": date_str,
                        "emotion": None,
                        "score": None,
                        "color": "#E5E7EB"
                    })
            
            return result
    
    def get_sentiment_trend(self, days: int = 30) -> List[Dict]:
        """获取情感趋势"""
        sql = """
        SELECT date, AVG(sentiment_score) as avg_score, COUNT(*) as count
        FROM diary_entries 
        WHERE date >= date('now', ?)
        GROUP BY date
        ORDER BY date
        """
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, (f'-{days} days',)).fetchall()
            return [
                {
                    "date": row['date'],
                    "avg_score": row['avg_score'],
                    "count": row['count']
                }
                for row in rows
            ]
    
    # ==================== 运动记录 CRUD ====================
    
    def add_exercise(self, exercise_data: Dict) -> int:
        """添加运动记录"""
        sql = """
        INSERT INTO exercises (entry_id, exercise_type, duration_minutes, calories, date)
        VALUES (?, ?, ?, ?, ?)
        """
        
        params = (
            exercise_data.get('entry_id'),
            exercise_data.get('exercise_type'),
            exercise_data.get('duration_minutes', 0),
            exercise_data.get('calories', 0),
            exercise_data.get('date', datetime.now().strftime("%Y-%m-%d"))
        )
        
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            return cursor.lastrowid
    
    def get_exercises(self, start_date: Optional[str] = None, 
                      end_date: Optional[str] = None) -> List[Dict]:
        """获取运动记录列表"""
        conditions = []
        params = []
        
        if start_date:
            conditions.append("date >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        sql = f"SELECT * FROM exercises WHERE {where_clause} ORDER BY date DESC"
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(row) for row in rows]
    
    def get_exercise_stats(self, start_date: Optional[str] = None,
                           end_date: Optional[str] = None) -> Dict:
        """获取运动统计"""
        conditions = []
        params = []
        
        if start_date:
            conditions.append("date >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        sql = f"""
        SELECT 
            COUNT(*) as total_count,
            SUM(duration_minutes) as total_minutes,
            SUM(calories) as total_calories
        FROM exercises 
        WHERE {where_clause}
        """
        
        with self.get_connection() as conn:
            row = conn.execute(sql, params).fetchone()
            
            return {
                "exercise_count": row['total_count'] or 0,
                "total_minutes": row['total_minutes'] or 0,
                "total_calories": row['total_calories'] or 0
            }
    
    # ==================== 搜索功能 ====================
    
    def search_entries(self, keyword: str, limit: int = 20) -> List[Dict]:
        """搜索日记"""
        sql = """
        SELECT * FROM diary_entries 
        WHERE content LIKE ? OR keywords LIKE ?
        ORDER BY date DESC
        LIMIT ?
        """
        
        pattern = f"%{keyword}%"
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, (pattern, pattern, limit)).fetchall()
            return [dict(row) for row in rows]
    
    # ==================== 月经日历功能 ====================
    
    def add_menstrual_cycle(self, user_id: str, cycle_data: Dict) -> int:
        """添加经期记录"""
        sql = """
        INSERT INTO menstrual_cycles (
            user_id, period_start, period_end, cycle_length, 
            flow_intensity, symptoms, notes, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        now = datetime.now().isoformat()
        params = (
            user_id,
            cycle_data.get('period_start'),
            cycle_data.get('period_end'),
            cycle_data.get('cycle_length', 28),
            cycle_data.get('flow_intensity', 'normal'),
            json.dumps(cycle_data.get('symptoms', []), ensure_ascii=False) if cycle_data.get('symptoms') else None,
            cycle_data.get('notes'),
            now
        )
        
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            return cursor.lastrowid
    
    def get_menstrual_cycles(self, user_id: str, start_date: Optional[str] = None, 
                             end_date: Optional[str] = None) -> List[Dict]:
        """获取经期记录列表"""
        conditions = ["user_id = ?"]
        params = [user_id]
        
        if start_date:
            conditions.append("period_start >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("period_start <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions)
        sql = f"""
        SELECT * FROM menstrual_cycles 
        WHERE {where_clause}
        ORDER BY period_start DESC
        """
        
        with self.get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()
            cycles = []
            for row in rows:
                cycle = dict(row)
                if cycle.get('symptoms'):
                    try:
                        cycle['symptoms'] = json.loads(cycle['symptoms'])
                    except:
                        cycle['symptoms'] = []
                cycles.append(cycle)
            return cycles
    
    def update_menstrual_cycle(self, cycle_id: int, update_data: Dict) -> bool:
        """更新经期记录"""
        if not update_data:
            return False
        
        now = datetime.now().isoformat()
        update_data['updated_at'] = now
        
        fields = []
        params = []
        
        for key, value in update_data.items():
            if key in ['period_start', 'period_end', 'cycle_length', 
                      'flow_intensity', 'symptoms', 'notes', 'updated_at']:
                fields.append(f"{key} = ?")
                if key == 'symptoms' and isinstance(value, list):
                    params.append(json.dumps(value, ensure_ascii=False))
                else:
                    params.append(value)
        
        if not fields:
            return False
        
        params.append(cycle_id)
        sql = f"UPDATE menstrual_cycles SET {', '.join(fields)} WHERE id = ?"
        
        with self.get_connection() as conn:
            cursor = conn.execute(sql, params)
            return cursor.rowcount > 0
    
    def delete_menstrual_cycle(self, cycle_id: int) -> bool:
        """删除经期记录"""
        sql = "DELETE FROM menstrual_cycles WHERE id = ?"
        
        with self.get_connection() as conn:
            cursor = conn.execute(sql, (cycle_id,))
            return cursor.rowcount > 0
    
    def get_menstrual_stats(self, user_id: str) -> Dict:
        """获取经期统计数据"""
        cycles = self.get_menstrual_cycles(user_id)
        
        if not cycles:
            return {
                "total_cycles": 0,
                "avg_cycle_length": 0,
                "avg_period_length": 0,
                "regularity": "unknown",
                "last_period": None,
                "predicted_next": None
            }
        
        # 计算平均周期长度
        cycle_lengths = []
        period_lengths = []
        
        for i, cycle in enumerate(cycles):
            if cycle.get('cycle_length'):
                cycle_lengths.append(cycle['cycle_length'])
            
            if cycle.get('period_start') and cycle.get('period_end'):
                start = datetime.strptime(cycle['period_start'], '%Y-%m-%d')
                end = datetime.strptime(cycle['period_end'], '%Y-%m-%d')
                period_length = (end - start).days + 1
                period_lengths.append(period_length)
        
        avg_cycle_length = sum(cycle_lengths) / len(cycle_lengths) if cycle_lengths else 28
        avg_period_length = sum(period_lengths) / len(period_lengths) if period_lengths else 5
        
        # 评估规律性
        if len(cycle_lengths) >= 3:
            variance = sum((x - avg_cycle_length) ** 2 for x in cycle_lengths) / len(cycle_lengths)
            std_dev = variance ** 0.5
            if std_dev <= 2:
                regularity = "regular"
            elif std_dev <= 4:
                regularity = "somewhat_regular"
            else:
                regularity = "irregular"
        else:
            regularity = "insufficient_data"
        
        # 最近一次经期
        last_period = cycles[0]['period_start'] if cycles else None
        
        # 预测下一次经期
        predicted_next = None
        if last_period and cycle_lengths:
            next_date = datetime.strptime(last_period, '%Y-%m-%d') + timedelta(days=int(avg_cycle_length))
            predicted_next = next_date.strftime('%Y-%m-%d')
        
        return {
            "total_cycles": len(cycles),
            "avg_cycle_length": round(avg_cycle_length, 1),
            "avg_period_length": round(avg_period_length, 1),
            "regularity": regularity,
            "last_period": last_period,
            "predicted_next": predicted_next
        }


def get_database(db_path: str = "data/diary.db") -> DatabaseManager:
    """获取数据库实例"""
    return DatabaseManager(db_path)


if __name__ == "__main__":
    db = DatabaseManager("data/diary.db")
    db.init_schema()
    print("数据库初始化成功！")
    
    print(f"日记总数: {db.get_entry_count()}")
    
    stats = db.get_weekly_stats()
    print(f"周统计: {stats}")
