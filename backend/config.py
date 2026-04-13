"""
配置文件
包含应用的所有配置项
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

# 加载.env文件
load_dotenv()


class Config:
    """配置类"""
    
    # 应用配置
    APP_NAME = "智能情绪日记助手"
    APP_VERSION = "1.0.0"
    DEBUG = True
    
    # 服务器配置
    SERVER_HOST = "0.0.0.0"
    SERVER_PORT = 5000
    
    # 数据库配置
    DATABASE_PATH = "data/diary.db"
    
    # 情绪分析配置
    EMOTION_CONFIG: Dict[str, Any] = {
        "sentiment_threshold_positive": 0.6,
        "sentiment_threshold_negative": 0.4,
        "max_keywords": 5,
        "min_keyword_length": 2
    }
    
    # 报告配置
    REPORT_CONFIG: Dict[str, Any] = {
        "weekly": {
            "days": 7,
            "default_limit": 10
        },
        "monthly": {
            "days": 30,
            "default_limit": 30
        }
    }
    
    # 前端配置
    FRONTEND_CONFIG: Dict[str, Any] = {
        "api_base_url": "http://localhost:5000/api",
        "timeout": 30
    }
    
    # AI API配置
    AI_CONFIG: Dict[str, Any] = {
        "deepseek_api_key": os.getenv("DEEPSEEK_API_KEY", ""),
        "deepseek_base_url": "https://api.deepseek.com/v1",
        "deepseek_model": "deepseek-chat",
        "timeout": 30
    }
    
    # 日志配置
    LOG_CONFIG: Dict[str, str] = {
        "level": "INFO",
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    }
    
    @classmethod
    def get_database_url(cls) -> str:
        """获取数据库URL"""
        return cls.DATABASE_PATH
    
    @classmethod
    def get_api_base_url(cls) -> str:
        """获取API基础URL"""
        return cls.FRONTEND_CONFIG["api_base_url"]
    
    @classmethod
    def load_from_env(cls) -> "Config":
        """从环境变量加载配置"""
        if os.getenv("DEBUG"):
            cls.DEBUG = os.getenv("DEBUG").lower() == "true"
        
        if os.getenv("SERVER_PORT"):
            cls.SERVER_PORT = int(os.getenv("SERVER_PORT"))
        
        if os.getenv("DATABASE_PATH"):
            cls.DATABASE_PATH = os.getenv("DATABASE_PATH")
        
        # 加载AI配置
        if os.getenv("DEEPSEEK_API_KEY"):
            cls.AI_CONFIG["deepseek_api_key"] = os.getenv("DEEPSEEK_API_KEY")
        
        if os.getenv("DEEPSEEK_BASE_URL"):
            cls.AI_CONFIG["deepseek_base_url"] = os.getenv("DEEPSEEK_BASE_URL")
        
        return cls


# 开发环境配置
class DevelopmentConfig(Config):
    DEBUG = True
    SERVER_PORT = 5000


# 测试环境配置
class TestingConfig(Config):
    DEBUG = True
    DATABASE_PATH = "data/test_diary.db"


# 生产环境配置
class ProductionConfig(Config):
    DEBUG = False
    SERVER_PORT = 8080
    DATABASE_PATH = "/var/data/diary.db"


# 配置映射
config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig
}


def get_config(env: str = "default") -> Config:
    """
    获取配置
    
    Args:
        env: 环境名称 (development/testing/production)
        
    Returns:
        配置实例
    """
    config_class = config_map.get(env, config_map["default"])
    return config_class()
