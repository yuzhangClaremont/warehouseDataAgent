import re
from typing import List, Dict, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class SQLRAGQuery:
    """SQL RAG 查询器 - 基于示例 SQL 进行相似性匹配"""
    
    def __init__(self, sql_file_path: str = "sql.txt"):
        self.sql_file_path = sql_file_path
        self.examples = self._load_sql_examples()
        self.vectorizer = TfidfVectorizer()
        self._build_vector_space()
    
    def _load_sql_examples(self) -> List[Dict[str, str]]:
        """加载 SQL 示例文件"""
        examples = []
        
        try:
            with open(self.sql_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 使用正则表达式解析示例
            pattern = r'(\d+\.\d+\s+)?([^\n]+)\n\s*sql\s*\n(.*?)(?=\n\d+\.\d+|\Z)'
            matches = re.findall(pattern, content, re.DOTALL)
            
            for match in matches:
                description = match[1].strip()
                sql_code = match[2].strip()
                
                # 清理 SQL 代码
                sql_code = re.sub(r'^--.*\n', '', sql_code, flags=re.MULTILINE)
                sql_code = re.sub(r'\s+', ' ', sql_code).strip()
                
                examples.append({
                    'description': description,
                    'sql': sql_code,
                    'full_text': f"{description} {sql_code}"
                })
                
        except Exception as e:
            print(f"加载 SQL 示例文件失败: {e}")
            
        return examples
    
    def _build_vector_space(self):
        """构建向量空间"""
        if not self.examples:
            return
        
        # 提取所有示例的文本
        texts = [example['full_text'] for example in self.examples]
        
        # 构建 TF-IDF 向量
        # texts = ["查询描述1 SQL代码1", "查询描述2 SQL代码2", ...]
        self.tfidf_matrix = self.vectorizer.fit_transform(texts)
    
    def find_best_match(self, query: str, top_k: int = 3) -> List[Tuple[Dict[str, str], float]]:
        """
        查找与查询最匹配的 SQL 示例
        
        Args:
            query: 自然语言查询
            top_k: 返回前几个最匹配的结果
            
        Returns:
            匹配的示例和相似度分数列表
        """
        if not self.examples:
            return []
        
        # 将查询转换为向量
        query_vector = self.vectorizer.transform([query])
        
        # 计算相似度
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # 获取前 top_k 个最相似的结果
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0.1:  # 设置相似度阈值
                results.append((self.examples[idx], similarities[idx]))
        
        return results
    
    def adapt_sql_template(self, query: str, template_sql: str) -> str:
        """
        根据查询适配 SQL 模板
        
        Args:
            query: 自然语言查询
            template_sql: 模板 SQL
            
        Returns:
            适配后的 SQL
        """
        # 简单的关键词替换逻辑
        adapted_sql = template_sql
        
        # 根据查询中的关键词进行适配
        query_lower = query.lower()
        
        # 仓库位置适配
        if '洛杉矶' in query or 'la' in query_lower:
            adapted_sql = adapted_sql.replace("LIKE 'A-%'", "= 'LA'")
        elif '纽约' in query or 'ny' in query_lower:
            adapted_sql = adapted_sql.replace("LIKE 'A-%'", "= 'NY'")
        
        # 时间范围适配
        if '今天' in query or '今日' in query:
            adapted_sql = adapted_sql.replace("CURRENT_DATE + INTERVAL '30 days'", "CURRENT_DATE")
        elif '本周' in query:
            adapted_sql = adapted_sql.replace("CURRENT_DATE + INTERVAL '30 days'", "CURRENT_DATE + INTERVAL '7 days'")
        elif '本月' in query:
            adapted_sql = adapted_sql.replace("CURRENT_DATE + INTERVAL '30 days'", "CURRENT_DATE + INTERVAL '30 days'")
        
        # 数量限制适配
        if '所有' in query or '全部' in query:
            adapted_sql = re.sub(r'LIMIT \d+', '', adapted_sql)
        
        return adapted_sql.strip()
    
    def generate_sql_from_rag(self, query: str) -> Optional[str]:
        """
        使用 RAG 生成 SQL 查询
        
        Args:
            query: 自然语言查询
            
        Returns:
            生成的 SQL 查询，如果没有匹配则返回 None
        """
        # 查找最佳匹配
        matches = self.find_best_match(query, top_k=1)
        
        if not matches:
            return None
        
        best_match, similarity = matches[0]
        
        # 如果相似度足够高，直接使用或适配模板
        if similarity > 0.3:
            adapted_sql = self.adapt_sql_template(query, best_match['sql'])
            return adapted_sql
        
        return None
    
    def get_all_examples(self) -> List[Dict[str, str]]:
        """获取所有 SQL 示例"""
        return self.examples
    
    def get_example_count(self) -> int:
        """获取示例数量"""
        return len(self.examples)