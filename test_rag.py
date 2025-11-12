#!/usr/bin/env python3
"""
测试 RAG SQL 查询系统
"""

from sql_rag import SQLRAGQuery

def test_rag_system():
    """测试 RAG 系统"""
    print("🧪 测试 RAG SQL 查询系统")
    print("=" * 50)
    
    # 初始化 RAG 查询器
    rag_query = SQLRAGQuery()
    
    # 显示加载的示例数量
    example_count = rag_query.get_example_count()
    print(f"📊 已加载 {example_count} 个 SQL 示例")
    
    # 显示所有示例
    examples = rag_query.get_all_examples()
    for i, example in enumerate(examples, 1):
        print(f"\n📋 示例 {i}: {example['description']}")
        print(f"   SQL: {example['sql'][:100]}...")
    
    # 测试查询
    test_queries = [
        "查询低库存产品",
        "查询洛杉矶仓库的库存",
        "查找即将过期的产品",
        "查询今天的订单",
        "查询所有产品信息",
        "这是一个不相关的查询"
    ]
    
    print("\n🔍 测试查询匹配")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\n📝 查询: {query}")
        
        # 查找最佳匹配
        matches = rag_query.find_best_match(query, top_k=3)
        
        if matches:
            for match, similarity in matches:
                print(f"   🔍 匹配: {match['description']} (相似度: {similarity:.3f})")
        else:
            print("   ❌ 无匹配结果")
        
        # 尝试生成 SQL
        sql_result = rag_query.generate_sql_from_rag(query)
        if sql_result:
            print(f"   ✅ 生成的 SQL: {sql_result[:100]}...")
        else:
            print("   ⚠️  无法生成 SQL，需要 LLM 辅助")

def test_specific_queries():
    """测试特定查询"""
    print("\n🎯 测试特定查询适配")
    print("=" * 50)
    
    rag_query = SQLRAGQuery()
    
    test_cases = [
        ("查询低库存产品", "低库存查询"),
        ("查询洛杉矶仓库的库存情况", "仓库位置查询"),
        ("查找30天内过期的产品", "过期产品查询"),
        ("查询今天需要处理的订单", "今日订单查询"),
        ("查询所有产品的库存", "所有产品查询")
    ]
    
    for query, expected_type in test_cases:
        print(f"\n📝 查询: {query}")
        print(f"   期望类型: {expected_type}")
        
        sql_result = rag_query.generate_sql_from_rag(query)
        if sql_result:
            print(f"   ✅ 生成的 SQL: {sql_result[:120]}...")
        else:
            print("   ⚠️  无法生成 SQL")

if __name__ == "__main__":
    try:
        test_rag_system()
        test_specific_queries()
        print("\n🎉 RAG 系统测试完成！")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()