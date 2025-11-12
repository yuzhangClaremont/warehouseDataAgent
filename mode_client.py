import requests
import json
from typing import Dict, List, Any, Optional
from config import Config

class ModeAPIClient:
    """Mode API 客户端"""
    
    def __init__(self):
        self.api_token = Config.MODE_API_TOKEN
        self.base_url = Config.MODE_API_HOST
        self.headers = {
            'Authorization': f'Token {self.api_token}',
            'Content-Type': 'application/json'
        }
    
    def execute_query(self, sql_query: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """
        执行 SQL 查询
        
        Args:
            sql_query: SQL 查询语句
            parameters: 查询参数
            
        Returns:
            查询结果列表
        """
        try:
            # Mode API 查询端点
            url = f"{self.base_url}/api/query"
            
            payload = {
                "query": sql_query,
                "parameters": parameters or {}
            }
            
            response = requests.post(
                url, 
                headers=self.headers, 
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('data', [])
            else:
                raise Exception(f"Mode API 错误: {response.status_code} - {response.text}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求失败: {str(e)}")
    
    def test_connection(self) -> bool:
        """测试 Mode API 连接"""
        try:
            # 执行一个简单的测试查询
            test_query = "SELECT 1 as test"
            result = self.execute_query(test_query)
            return len(result) > 0 and result[0].get('test') == 1
        except Exception:
            return False

class DatabaseSchema:
    """数据库模式管理类"""
    
    # 数据库表结构定义
    TABLES = {
        "products": {
            "columns": ["product_id", "product_name", "product_sku", "category_id", "unit_price"],
            "description": "产品信息表"
        },
        "product_inventory": {
            "columns": ["inventory_id", "product_id", "warehouse_location", "current_quantity"],
            "description": "产品库存表"
        },
        "orders": {
            "columns": ["order_id", "order_number", "order_status", "order_date", "total_amount"],
            "description": "订单表"
        },
        "order_items": {
            "columns": ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
            "description": "订单项表"
        },
        "users": {
            "columns": ["user_id", "username", "role", "department"],
            "description": "用户表"
        }
    }
    
    # 常用查询模式
    QUERY_PATTERNS = {
        "库存查询": {
            "description": "查询特定仓库或产品的库存信息",
            "template": """
SELECT p.product_name, p.product_sku, pi.warehouse_location, pi.current_quantity
FROM products p
JOIN product_inventory pi ON p.product_id = pi.product_id
WHERE {conditions}
ORDER BY pi.current_quantity DESC
"""
        },
        "订单状态": {
            "description": "查询订单状态和详细信息",
            "template": """
SELECT o.order_id, o.order_number, o.order_status, o.order_date, o.total_amount,
       u.username as customer_name
FROM orders o
JOIN users u ON o.user_id = u.user_id
WHERE {conditions}
ORDER BY o.order_date DESC
"""
        },
        "产品信息": {
            "description": "查询产品详细信息",
            "template": """
SELECT p.product_id, p.product_name, p.product_sku, p.category_id, p.unit_price,
       SUM(pi.current_quantity) as total_inventory
FROM products p
LEFT JOIN product_inventory pi ON p.product_id = pi.product_id
WHERE {conditions}
GROUP BY p.product_id, p.product_name, p.product_sku, p.category_id, p.unit_price
"""
        }
    }
    
    @classmethod
    def get_schema_info(cls) -> str:
        """获取数据库模式信息"""
        schema_info = "数据库表结构:\n"
        for table_name, table_info in cls.TABLES.items():
            schema_info += f"\n{table_name} ({table_info['description']}):\n"
            schema_info += f"  列: {', '.join(table_info['columns'])}\n"
        
        schema_info += "\n常用查询模式:\n"
        for pattern_name, pattern_info in cls.QUERY_PATTERNS.items():
            schema_info += f"\n{pattern_name}: {pattern_info['description']}\n"
        
        return schema_info
    
    @classmethod
    def get_query_template(cls, pattern_name: str) -> Optional[str]:
        """获取查询模板"""
        return cls.QUERY_PATTERNS.get(pattern_name, {}).get('template')