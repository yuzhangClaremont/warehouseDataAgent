#!/usr/bin/env python3
"""
仓库管理 CLI Agent 简化测试脚本
用于测试基本功能，不依赖外部 API
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_pdf_generation():
    """测试 PDF 生成功能"""
    print("📄 测试 PDF 生成功能...")
    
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
            return True
        else:
            print("❌ 文件生成失败")
            return False
            
    except Exception as e:
        print(f"❌ PDF 生成失败: {e}")
        return False

def test_sql_generator():
    """测试 SQL 生成器基本功能"""
    print("\n🤖 测试 SQL 生成器基本功能...")
    
    from sql_generator import SQLGenerator
    
    generator = SQLGenerator()
    
    try:
        # 测试模式检测
        pattern = generator.detect_query_pattern("查询库存")
        print(f"✅ 模式检测: {pattern}")
        
        pattern = generator.detect_query_pattern("查询订单")
        print(f"✅ 模式检测: {pattern}")
        
        pattern = generator.detect_query_pattern("查询产品")
        print(f"✅ 模式检测: {pattern}")
        
        return True
    except Exception as e:
        print(f"❌ SQL 生成器测试失败: {e}")
        return False

def test_config():
    """测试配置加载"""
    print("🔧 测试配置加载...")
    
    from config import Config
    
    try:
        # 测试配置类的基本属性
        print(f"✅ 配置类加载成功")
        print(f"   默认仓库: {Config.DEFAULT_WAREHOUSE}")
        print(f"   默认时间范围: {Config.DEFAULT_TIME_RANGE}")
        
        # 测试配置验证（应该会失败，因为没有配置 API 密钥）
        try:
            Config.validate_config()
            print("✅ 配置验证通过")
        except ValueError as e:
            print(f"⚠️  配置验证失败（预期）: {e}")
        
        return True
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

def test_mode_client():
    """测试 Mode 客户端基本功能"""
    print("\n🌐 测试 Mode 客户端基本功能...")
    
    from mode_client import DatabaseSchema
    
    try:
        # 测试数据库模式信息
        schema_info = DatabaseSchema.get_schema_info()
        print(f"✅ 数据库模式信息获取成功")
        print(f"   表数量: {len(DatabaseSchema.TABLES)}")
        
        # 测试查询模板
        template = DatabaseSchema.get_query_template("库存查询")
        if template:
            print(f"✅ 库存查询模板获取成功")
        
        template = DatabaseSchema.get_query_template("订单状态")
        if template:
            print(f"✅ 订单状态模板获取成功")
        
        return True
    except Exception as e:
        print(f"❌ Mode 客户端测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🏭 仓库管理 CLI Agent 简化测试套件")
    print("=" * 50)
    
    # 测试配置
    config_success = test_config()
    
    # 测试 SQL 生成器
    sql_success = test_sql_generator()
    
    # 测试 Mode 客户端
    mode_success = test_mode_client()
    
    # 测试 PDF 生成
    pdf_success = test_pdf_generation()
    
    print("\n" + "=" * 50)
    print("📊 测试结果汇总:")
    print(f"   配置测试: {'✅ 通过' if config_success else '❌ 失败'}")
    print(f"   SQL 生成器: {'✅ 通过' if sql_success else '❌ 失败'}")
    print(f"   Mode 客户端: {'✅ 通过' if mode_success else '❌ 失败'}")
    print(f"   PDF 生成: {'✅ 通过' if pdf_success else '❌ 失败'}")
    
    total_success = config_success and sql_success and mode_success and pdf_success
    
    if total_success:
        print("\n🎉 所有基础功能测试通过！")
        print("💡 要使用完整功能，请配置 API 密钥:")
        print("   1. 运行 'python cli.py setup' 配置 API 密钥")
        print("   2. 编辑 .env 文件设置正确的 API 密钥")
    else:
        print("\n⚠️  部分测试失败，请检查错误信息")
    
    print("\n🚀 使用说明:")
    print("   python cli.py demo --verbose  # 运行演示（需要配置 API）")
    print("   python cli.py query --query '查询库存'  # 单个查询")
    print("   python cli.py batch --file example_queries.txt  # 批量查询")

if __name__ == "__main__":
    main()