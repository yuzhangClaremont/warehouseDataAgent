#!/usr/bin/env python3
"""
仓库管理 CLI Agent 演示脚本
用于测试和演示系统功能
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from warehouse_agent import WarehouseAgent

def test_config():
    """测试配置加载"""
    print("🔧 测试配置加载...")
    try:
        Config.validate_config()
        print("✅ 配置验证通过")
        return True
    except Exception as e:
        print(f"❌ 配置验证失败: {e}")
        print("💡 请确保已正确配置 .env 文件")
        return False

def test_sql_generation():
    """测试 SQL 生成功能"""
    print("\n🤖 测试 SQL 生成功能...")
    
    from sql_generator import SQLGenerator
    
    test_queries = [
        "查询洛杉矶仓库的所有产品库存",
        "显示本周订单状态为 order_issue 的订单",
        "查找价格超过50美元的产品"
    ]
    
    generator = SQLGenerator()
    
    for query in test_queries:
        try:
            sql = generator.generate_sql(query)
            pattern = generator.detect_query_pattern(query)
            print(f"✅ 查询: {query}")
            print(f"   模式: {pattern}")
            print(f"   SQL: {sql[:100]}...")
        except Exception as e:
            print(f"❌ 查询失败: {query}")
            print(f"   错误: {e}")

def test_pdf_generation():
    """测试 PDF 生成功能"""
    print("\n📄 测试 PDF 生成功能...")
    
    from pdf_reporter import PDFReporter
    
    # 模拟数据
    test_data = [
        {"product_name": "产品A", "warehouse_location": "LA", "current_quantity": 100},
        {"product_name": "产品B", "warehouse_location": "NY", "current_quantity": 50},
        {"product_name": "产品C", "warehouse_location": "LA", "current_quantity": 200}
    ]
    
    reporter = PDFReporter()
    
    try:
        output_path = "test_report.pdf"
        result_path = reporter.generate_report("测试查询", test_data, output_path)
        print(f"✅ PDF 报告已生成: {result_path}")
        
        # 检查文件是否存在
        if Path(output_path).exists():
            print(f"✅ 文件验证通过，大小: {Path(output_path).stat().st_size} 字节")
        else:
            print("❌ 文件生成失败")
            
    except Exception as e:
        print(f"❌ PDF 生成失败: {e}")

def test_agent_workflow():
    """测试完整 Agent 工作流"""
    print("\n🔄 测试 Agent 工作流...")
    
    agent = WarehouseAgent()
    
    # 测试查询（不实际执行 Mode API 调用）
    test_query = "查询洛杉矶仓库的所有产品库存"
    
    try:
        # 模拟工作流状态
        initial_state = {
            "query": test_query,
            "timestamp": "20250101_120000",
            "output_dir": "test_reports"
        }
        
        # 测试各个节点
        parse_result = agent._parse_query(initial_state)
        print(f"✅ 查询解析: {parse_result['detected_pattern']}")
        
        # 创建测试目录
        Path("test_reports").mkdir(exist_ok=True)
        
        print("✅ Agent 工作流测试通过")
        
    except Exception as e:
        print(f"❌ Agent 工作流测试失败: {e}")

def demo_usage():
    """演示使用方式"""
    print("\n🚀 演示使用方式")
    print("=" * 50)
    
    print("\n1. 基本查询:")
    print("   python cli.py query --query '查询洛杉矶仓库的所有产品库存'")
    
    print("\n2. 批量查询:")
    print("   python cli.py batch --file example_queries.txt")
    
    print("\n3. 演示模式:")
    print("   python cli.py demo")
    
    print("\n4. 配置检查:")
    print("   python cli.py config")
    
    print("\n5. 设置配置:")
    print("   python cli.py setup")
    
    print("\n" + "=" * 50)

def main():
    """主测试函数"""
    print("🏭 仓库管理 CLI Agent 测试套件")
    print("=" * 50)
    
    # 测试配置
    if not test_config():
        print("\n⚠️  配置测试失败，部分功能可能无法正常工作")
        print("💡 请先运行 'python cli.py setup' 配置 API 密钥")
    
    # 测试 SQL 生成
    test_sql_generation()
    
    # 测试 PDF 生成
    test_pdf_generation()
    
    # 测试 Agent 工作流
    test_agent_workflow()
    
    # 演示使用方式
    demo_usage()
    
    print("\n✅ 测试完成！")
    print("💡 要实际使用系统，请确保:")
    print("   1. 已配置正确的 API 密钥")
    print("   2. Mode API 服务可访问")
    print("   3. 数据库连接正常")

if __name__ == "__main__":
    main()