from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.language_models import BaseChatModel
from langchain_core.callbacks.manager import CallbackManagerForLLMRun
from langchain_core.outputs import ChatGeneration, ChatResult
from typing import Dict, List, Optional, Any
import requests
import json
import sqlparse
from config import Config
from mode_client import DatabaseSchema
from sql_rag import SQLRAGQuery

class DeepSeekChatModel(BaseChatModel):
    """DeepSeek 聊天模型"""
    
    model_name: str = "deepseek-chat"
    api_key: str
    base_url: str = "https://api.deepseek.com"
    temperature: float = 0
    
    def _generate(
        self,
        messages: List[Dict[str, Any]],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """生成聊天结果"""
        
        # 转换 LangChain 消息格式为 DeepSeek API 格式
        api_messages = []
        for message in messages:
            if hasattr(message, 'type'):
                # LangChain 消息对象
                api_messages.append({
                    "role": message.type if message.type != 'human' else 'user',
                    "content": message.content
                })
            else:
                # 字典格式消息
                api_messages.append(message)
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model_name,
            "messages": api_messages,
            "temperature": self.temperature,
            "stream": False
        }
        
        if stop:
            payload["stop"] = stop
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code != 200:
            raise Exception(f"DeepSeek API 错误: {response.status_code} - {response.text}")
        
        result = response.json()
        
        # 提取回复内容
        content = result["choices"][0]["message"]["content"]
        
        # 创建 ChatGeneration 对象
        generation = ChatGeneration(
            message=HumanMessage(content=content)
        )
        
        return ChatResult(generations=[generation])
    
    @property
    def _llm_type(self) -> str:
        return "deepseek"

class SQLGenerator:
    """SQL 查询生成器"""
    
    def __init__(self):
        self.llm = DeepSeekChatModel(
            model_name=Config.DEEPSEEK_MODEL,
            api_key=Config.DEEPSEEK_API_KEY,
            base_url=Config.DEEPSEEK_API_BASE,
            temperature=0
        )
        
        # 初始化 RAG 查询器
        self.rag_query = SQLRAGQuery()
        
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
        # 首先尝试使用 RAG 系统匹配示例 SQL
        rag_sql = self.rag_query.generate_sql_from_rag(natural_language_query)
        
        if rag_sql:
            print(f"✅ 使用 RAG 匹配到相似查询，相似度较高")
            return rag_sql
        
        # 如果没有匹配到合适的示例，使用 LLM 生成 SQL
        print(f"⚠️  RAG 未匹配到合适示例，使用 LLM 生成 SQL")
        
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