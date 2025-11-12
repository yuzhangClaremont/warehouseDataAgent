from langgraph.graph import StateGraph
from typing import Dict, Any, List
import json
from config import Config
from sql_generator import SQLGenerator, DeepSeekChatModel
from mode_client import ModeAPIClient
from pdf_reporter import PDFReporter

class WarehouseAgent:
    """仓库管理 Agent"""
    
    def __init__(self):
        # 初始化组件
        self.llm = DeepSeekChatModel(
            model_name=Config.DEEPSEEK_MODEL,
            api_key=Config.DEEPSEEK_API_KEY,
            base_url=Config.DEEPSEEK_API_BASE,
            temperature=0
        )
        
        self.sql_generator = SQLGenerator()
        self.mode_client = ModeAPIClient()
        self.pdf_reporter = PDFReporter()
        
        # 构建工作流图
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """构建 LangGraph 工作流"""
        workflow = StateGraph(dict)
        
        # 定义节点
        workflow.add_node("parse_query", self._parse_query)
        workflow.add_node("generate_sql", self._generate_sql)
        workflow.add_node("execute_query", self._execute_query)
        workflow.add_node("generate_report", self._generate_report)
        workflow.add_node("handle_error", self._handle_error)
        
        # 定义边（正常流程）
        workflow.add_edge("parse_query", "generate_sql")
        workflow.add_edge("generate_sql", "execute_query")
        workflow.add_edge("execute_query", "generate_report")
        
        # 错误处理边
        workflow.add_conditional_edges(
            "parse_query",
            self._check_parse_result,
            {
                "continue": "generate_sql",
                "error": "handle_error"
            }
        )
        
        workflow.add_conditional_edges(
            "generate_sql",
            self._check_sql_validity,
            {
                "continue": "execute_query",
                "error": "handle_error"
            }
        )
        
        workflow.add_conditional_edges(
            "execute_query",
            self._check_query_result,
            {
                "continue": "generate_report",
                "error": "handle_error"
            }
        )
        
        # 设置入口点
        workflow.set_entry_point("parse_query")
        
        return workflow.compile()
    
    def _parse_query(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """解析自然语言查询"""
        query = state.get("query", "")
        
        # 检测查询模式
        pattern = self.sql_generator.detect_query_pattern(query)
        
        return {
            "original_query": query,
            "detected_pattern": pattern,
            "status": "parsed"
        }
    
    def _generate_sql(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """生成 SQL 查询"""
        query = state["original_query"]
        
        try:
            sql_query = self.sql_generator.generate_sql(query)
            return {
                "sql_query": sql_query,
                "status": "sql_generated"
            }
        except Exception as e:
            return {
                "error": f"SQL 生成失败: {str(e)}",
                "status": "error"
            }
    
    def _execute_query(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行 SQL 查询"""
        sql_query = state["sql_query"]
        
        try:
            results = self.mode_client.execute_query(sql_query)
            return {
                "query_results": results,
                "result_count": len(results),
                "status": "query_executed"
            }
        except Exception as e:
            return {
                "error": f"查询执行失败: {str(e)}",
                "status": "error"
            }
    
    def _generate_report(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """生成 PDF 报告"""
        query = state["original_query"]
        results = state["query_results"]
        
        try:
            # 生成报告文件名
            timestamp = state.get("timestamp", "report")
            output_path = f"reports/warehouse_report_{timestamp}.pdf"
            
            # 生成 PDF 报告
            report_path = self.pdf_reporter.generate_report(query, results, output_path)
            
            return {
                "report_path": report_path,
                "status": "report_generated",
                "message": f"报告已生成: {report_path}"
            }
        except Exception as e:
            return {
                "error": f"报告生成失败: {str(e)}",
                "status": "error"
            }
    
    def _handle_error(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """错误处理"""
        error_message = state.get("error", "未知错误")
        
        return {
            "error": error_message,
            "status": "failed",
            "message": f"处理失败: {error_message}"
        }
    
    def _check_parse_result(self, state: Dict[str, Any]) -> str:
        """检查解析结果"""
        if state.get("status") == "parsed":
            return "continue"
        return "error"
    
    def _check_sql_validity(self, state: Dict[str, Any]) -> str:
        """检查 SQL 有效性"""
        if state.get("status") == "sql_generated" and state.get("sql_query"):
            return "continue"
        return "error"
    
    def _check_query_result(self, state: Dict[str, Any]) -> str:
        """检查查询结果"""
        if state.get("status") == "query_executed":
            return "continue"
        return "error"
    
    def process_query(self, query: str, output_dir: str = "reports") -> Dict[str, Any]:
        """
        处理自然语言查询
        
        Args:
            query: 自然语言查询
            output_dir: 输出目录
            
        Returns:
            处理结果
        """
        from datetime import datetime
        
        # 初始化状态
        initial_state = {
            "query": query,
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "output_dir": output_dir
        }
        
        try:
            # 执行工作流
            result = self.workflow.invoke(initial_state)
            return result
        except Exception as e:
            return {
                "error": f"工作流执行失败: {str(e)}",
                "status": "failed"
            }
    
    def batch_process(self, queries: List[str], output_dir: str = "reports") -> Dict[str, Any]:
        """
        批量处理查询
        
        Args:
            queries: 查询列表
            output_dir: 输出目录
            
        Returns:
            批量处理结果
        """
        from datetime import datetime
        
        results = {}
        summary_report_data = {}
        
        for i, query in enumerate(queries):
            print(f"处理查询 {i+1}/{len(queries)}: {query[:50]}...")
            
            try:
                result = self.process_query(query, output_dir)
                results[query] = result
                
                # 收集数据用于汇总报告
                if result.get("status") == "report_generated":
                    summary_report_data[query] = {
                        "query": query,
                        "data": result.get("query_results", []),
                        "result_count": result.get("result_count", 0)
                    }
                
            except Exception as e:
                results[query] = {
                    "error": str(e),
                    "status": "failed"
                }
        
        # 生成汇总报告
        if summary_report_data:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            summary_path = f"{output_dir}/summary_report_{timestamp}.pdf"
            
            try:
                self.pdf_reporter.generate_summary_report(summary_report_data, summary_path)
                results["summary_report"] = summary_path
            except Exception as e:
                results["summary_error"] = str(e)
        
        return {
            "batch_results": results,
            "total_queries": len(queries),
            "successful_queries": len([r for r in results.values() if r.get("status") == "report_generated"]),
            "failed_queries": len([r for r in results.values() if r.get("status") == "failed"])
        }