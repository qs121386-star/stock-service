"""
简单的内存缓存实现
用于缓存股票数据，减少API调用频率
"""
import time
import logging
from typing import Any, Optional, Dict
from datetime import datetime, timedelta


logger = logging.getLogger(__name__)


class SimpleCache:
    """
    简单的内存缓存类

    使用字典存储缓存数据，支持TTL（生存时间）
    体现面向对象的封装：将缓存逻辑封装在类中
    """

    def __init__(self, default_ttl: int = 3000):
        """
        初始化缓存

        Args:
            default_ttl: 默认缓存过期时间（秒），默认5分钟
        """
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._default_ttl = default_ttl
        logger.info(f"SimpleCache initialized with TTL: {default_ttl}s")

    def get(self, key: str) -> Optional[Any]:
        """
        从缓存获取数据

        Args:
            key: 缓存键

        Returns:
            缓存的数据，如果不存在或已过期则返回None
        """
        if key not in self._cache:
            return None

        cache_entry = self._cache[key]
        expiry_time = cache_entry.get('expiry')

        # 检查是否过期
        if expiry_time and datetime.now() > expiry_time:
            # 删除过期数据
            del self._cache[key]
            logger.debug(f"Cache expired for key: {key}")
            return None

        logger.debug(f"Cache hit for key: {key}")
        return cache_entry.get('value')

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        设置缓存数据

        Args:
            key: 缓存键
            value: 要缓存的值
            ttl: 缓存过期时间（秒），如果为None则使用默认TTL
        """
        if ttl is None:
            ttl = self._default_ttl

        expiry_time = datetime.now() + timedelta(seconds=ttl)

        self._cache[key] = {
            'value': value,
            'expiry': expiry_time,
            'created_at': datetime.now()
        }

        logger.debug(f"Cache set for key: {key}, TTL: {ttl}s")

    def delete(self, key: str) -> None:
        """
        删除缓存数据

        Args:
            key: 缓存键
        """
        if key in self._cache:
            del self._cache[key]
            logger.debug(f"Cache deleted for key: {key}")

    def clear(self) -> None:
        """清空所有缓存"""
        self._cache.clear()
        logger.info("Cache cleared")

    def cleanup_expired(self) -> int:
        """
        清理所有过期的缓存条目

        Returns:
            清理的条目数量
        """
        now = datetime.now()
        expired_keys = [
            key for key, entry in self._cache.items()
            if entry.get('expiry') and now > entry['expiry']
        ]

        for key in expired_keys:
            del self._cache[key]

        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")

        return len(expired_keys)

    def get_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息

        Returns:
            包含缓存统计的字典
        """
        return {
            'total_entries': len(self._cache),
            'cache_keys': list(self._cache.keys())
        }

    def __len__(self) -> int:
        """返回缓存中的条目数量"""
        return len(self._cache)

    def __contains__(self, key: str) -> bool:
        """检查键是否在缓存中且未过期"""
        value = self.get(key)
        return value is not None
