from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Dict, List, Optional
import sqlparse
from config import Config
from mode_client import DatabaseSchema

class SQLGenerator:
    """SQL 查询生成器"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            openai_api_key=Config.OPENAI_API_KEY
        )
        
        # 系统提示词
        self.system_prompt = """
你是一个专业的 SQL 查询生成专家。你的任务是将自然语言查询转换为准确、高效的 SQL 查询语句。

数据库模式信息：
{database_schema}

重要规则：
1. 只生成 SELECT 查询，不要生成 INSERT、UPDATE、DELETE 语句
2. 使用适当的 JOIN 语句连接相关表
3. 包含必要的 WHERE 条件过滤
4. 使用 ORDER BY 进行合理的排序
5. 确保查询语法正确且安全
6. 优先使用已知的查询模式模板

请直接返回 SQL 查询语句，不要包含任何解释或额外文本。
"""
    
    def generate_sql(self, natural_language_query: str) -> str:
        """
        将自然语言查询转换为 SQL 查询
        
        Args:
            natural_language_query: 自然语言查询
            
        Returns:
            SQL 查询语句
        """
        # 获取数据库模式信息
        schema_info = DatabaseSchema.get_schema_info()
        
        # 构建完整的系统提示词
        system_message = self.system_prompt.format(database_schema=schema_info)
        
        # 构建消息
        messages = [
            SystemMessage(content=system_message),
            HumanMessage(content=natural_language_query)
        ]
        
        # 调用 LLM 生成 SQL
        response = self.llm.invoke(messages)
        sql_query = response.content.strip()
        
        # 验证和格式化 SQL
        sql_query = self._validate_and_format_sql(sql_query)
        
        return sql_query
    
    def _validate_and_format_sql(self, sql_query: str) -> str:
        """验证和格式化 SQL 查询"""
        try:
            # 使用 sqlparse 格式化 SQL
            formatted_sql = sqlparse.format(
                sql_query,
                reindent=True,
                keyword_case='upper'
            )
            
            # 确保是 SELECT 查询
            parsed = sqlparse.parse(formatted_sql)
            if parsed and parsed[0].get_type() == 'SELECT':
                return formatted_sql
            else:
                raise ValueError("生成的查询不是 SELECT 语句")
                
        except Exception as e:
            raise ValueError(f"SQL 验证失败: {str(e)}")
    
    def detect_query_pattern(self, natural_language_query: str) -> Optional[str]:
        """
        检测查询模式
        
        Args:
            natural_language_query: 自然语言查询
            
        Returns:
            查询模式名称或 None
        """
        query_patterns = DatabaseSchema.QUERY_PATTERNS
        
        # 简单的关键词匹配
        query_lower = natural_language_query.lower()
        
        if any(keyword in query_lower for keyword in ['库存', 'inventory', 'stock']):
            return "库存查询"
        elif any(keyword in query_lower for keyword in ['订单', 'order']):
            return "订单状态"
        elif any(keyword in query_lower for keyword in ['产品', 'product']):
            return "产品信息"
        
        return None