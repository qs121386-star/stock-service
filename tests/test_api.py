"""
测试API端点

展示如何测试FastAPI端点
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app


class TestAPI:
    """API测试类"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        return TestClient(app)

    def test_root_endpoint(self, client):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert "version" in data

    def test_health_check(self, client):
        """测试健康检查接口"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_get_stock_basic_info(self, client):
        """测试获取股票基本信息"""
        response = client.get("/api/v1/stocks/AAPL/basic")
        assert response.status_code == 200
        data = response.json()
        assert data["symbol"] == "AAPL"
        assert "name" in data
        assert "current_price" in data

    def test_validate_stock_symbol(self, client):
        """测试验证股票代码"""
        response = client.get("/api/v1/stocks/AAPL/validate")
        assert response.status_code == 200
        data = response.json()
        assert data["symbol"] == "AAPL"
        assert data["is_valid"] == True

    def test_invalid_stock_symbol(self, client):
        """测试无效股票代码"""
        response = client.get("/api/v1/stocks/INVALID123456/basic")
        # 应该返回错误状态码
        assert response.status_code in [400, 500]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
