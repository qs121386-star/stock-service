"""
应用配置管理

使用面向对象的方式管理配置，体现封装原则
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    应用配置类

    使用Pydantic的BaseSettings自动从环境变量加载配置
    体现了面向对象的封装：将配置相关的逻辑集中管理
    """

    # 应用配置
    app_name: str = "Stock Information API"
    app_version: str = "1.0.0"
    debug: bool = False

    # API配置
    api_prefix: str = "/api/v1"
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS配置
    cors_origins: list[str] = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]

    # 日志配置
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # 数据提供者配置
    default_provider: str = "yfinance"  # 可选: yfinance, akshare, tushare等

    # 缓存配置
    enable_cache: bool = False
    cache_ttl: int = 3000  # 缓存过期时间（秒）

    # 限流配置
    rate_limit_enabled: bool = False
    rate_limit_requests: int = 100  # 每分钟请求次数限制
    rate_limit_period: int = 60  # 限流周期（秒）

    # yfinance特定配置
    yfinance_timeout: int = 30  # 请求超时时间（秒）

    class Config:
        """Pydantic配置类"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


class DevelopmentSettings(Settings):
    """
    开发环境配置

    继承自Settings，体现面向对象的继承
    """
    debug: bool = True
    log_level: str = "DEBUG"


class ProductionSettings(Settings):
    """
    生产环境配置

    继承自Settings，体现面向对象的继承
    """
    debug: bool = False
    log_level: str = "WARNING"
    cors_origins: list[str] = []  # 生产环境应该指定具体域名


class TestSettings(Settings):
    """
    测试环境配置

    继承自Settings，体现面向对象的继承
    """
    debug: bool = True
    log_level: str = "DEBUG"
    enable_cache: bool = False


@lru_cache()
def get_settings(env: Optional[str] = None) -> Settings:
    """
    获取配置实例

    使用lru_cache确保配置单例
    体现工厂模式和单例模式

    Args:
        env: 环境名称 (development, production, test)

    Returns:
        Settings: 配置实例
    """
    if env is None:
        env = os.getenv("ENVIRONMENT", "development")

    env = env.lower()

    if env == "production":
        return ProductionSettings()
    elif env == "test":
        return TestSettings()
    else:
        return DevelopmentSettings()


# 创建全局配置实例
settings = get_settings()
