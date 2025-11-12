#!/usr/bin/env python3
"""
仓库管理 CLI Agent - 命令行界面
"""

import click
import sys
import os
from pathlib import Path
from typing import List, Optional
from config import Config
from warehouse_agent import WarehouseAgent

@click.group()
@click.version_option(version="1.0.0", prog_name="warehouse-cli")
def cli():
    """仓库管理 CLI Agent - 使用自然语言查询仓库数据并生成 PDF 报告"""
    pass

@cli.command()
@click.option('--query', '-q', help='自然语言查询语句')
@click.option('--file', '-f', type=click.Path(exists=True), help='包含查询语句的文件')
@click.option('--output', '-o', default='reports', help='输出目录路径')
@click.option('--verbose', '-v', is_flag=True, help='详细输出模式')
def query(query: Optional[str], file: Optional[str], output: str, verbose: bool):
    """执行单个查询并生成报告"""
    try:
        # 验证配置
        Config.validate_config()
        
        # 获取查询内容
        if query:
            queries = [query]
        elif file:
            with open(file, 'r', encoding='utf-8') as f:
                queries = [line.strip() for line in f if line.strip()]
        else:
            click.echo("错误: 必须提供 --query 或 --file 参数")
            sys.exit(1)
        
        if not queries:
            click.echo("错误: 没有有效的查询语句")
            sys.exit(1)
        
        # 创建输出目录
        Path(output).mkdir(parents=True, exist_ok=True)
        
        # 初始化 Agent
        agent = WarehouseAgent()
        
        # 处理查询
        for i, q in enumerate(queries):
            click.echo(f"\n处理查询 {i+1}/{len(queries)}:")
            click.echo(f"  查询: {q}")
            
            result = agent.process_query(q, output)
            
            if result.get('status') == 'report_generated':
                click.echo(f"  ✅ 成功生成报告: {result['report_path']}")
                if verbose:
                    click.echo(f"  结果数量: {result.get('result_count', 0)}")
            else:
                click.echo(f"  ❌ 处理失败: {result.get('error', '未知错误')}")
                if verbose:
                    click.echo(f"  详细错误: {result}")
        
        click.echo(f"\n✅ 所有查询处理完成！报告保存在: {output}")
        
    except Exception as e:
        click.echo(f"❌ 错误: {str(e)}")
        if verbose:
            import traceback
            click.echo(traceback.format_exc())
        sys.exit(1)

@cli.command()
@click.option('--queries', '-q', multiple=True, help='多个查询语句')
@click.option('--file', '-f', type=click.Path(exists=True), help='包含多个查询语句的文件')
@click.option('--output', '-o', default='reports', help='输出目录路径')
@click.option('--verbose', '-v', is_flag=True, help='详细输出模式')
def batch(queries: List[str], file: Optional[str], output: str, verbose: bool):
    """批量处理多个查询"""
    try:
        # 验证配置
        Config.validate_config()
        
        # 获取查询列表
        all_queries = list(queries)
        
        if file:
            with open(file, 'r', encoding='utf-8') as f:
                file_queries = [line.strip() for line in f if line.strip()]
                all_queries.extend(file_queries)
        
        if not all_queries:
            click.echo("错误: 必须提供 --queries 或 --file 参数")
            sys.exit(1)
        
        # 创建输出目录
        Path(output).mkdir(parents=True, exist_ok=True)
        
        # 初始化 Agent
        agent = WarehouseAgent()
        
        click.echo(f"开始批量处理 {len(all_queries)} 个查询...")
        
        # 批量处理
        result = agent.batch_process(all_queries, output)
        
        # 显示结果统计
        click.echo(f"\n📊 批量处理结果:")
        click.echo(f"  总查询数: {result['total_queries']}")
        click.echo(f"  成功查询: {result['successful_queries']}")
        click.echo(f"  失败查询: {result['failed_queries']}")
        
        if 'summary_report' in result:
            click.echo(f"  汇总报告: {result['summary_report']}")
        
        click.echo(f"\n✅ 批量处理完成！报告保存在: {output}")
        
    except Exception as e:
        click.echo(f"❌ 错误: {str(e)}")
        if verbose:
            import traceback
            click.echo(traceback.format_exc())
        sys.exit(1)

@cli.command()
def config():
    """显示当前配置信息"""
    try:
        click.echo("📋 当前配置信息:")
        click.echo(f"  OpenAI API Key: {'已配置' if Config.OPENAI_API_KEY else '未配置'}")
        click.echo(f"  Mode API Token: {'已配置' if Config.MODE_API_TOKEN else '未配置'}")
        click.echo(f"  Mode API Host: {Config.MODE_API_HOST}")
        click.echo(f"  默认仓库: {Config.DEFAULT_WAREHOUSE}")
        click.echo(f"  默认时间范围: {Config.DEFAULT_TIME_RANGE} 天")
        
        # 测试连接
        from mode_client import ModeAPIClient
        client = ModeAPIClient()
        
        click.echo("\n🔗 连接测试:")
        if client.test_connection():
            click.echo("  ✅ Mode API 连接正常")
        else:
            click.echo("  ❌ Mode API 连接失败")
            
    except Exception as e:
        click.echo(f"❌ 配置检查失败: {str(e)}")

@cli.command()
@click.option('--output', '-o', default='reports', help='输出目录路径')
@click.option('--verbose', '-v', is_flag=True, help='详细输出模式')
def demo(output: str, verbose: bool):
    """运行演示查询"""
    try:
        # 验证配置
        Config.validate_config()
        
        # 演示查询
        demo_queries = [
            "查询洛杉矶仓库中订单状态为 order_issue 的本周订单",
            "查找卖家ID为34的所有仓库产品，按时间从旧到新排序",
            "显示所有仓库的库存情况，按库存数量降序排列",
            "查询本周所有订单的状态和金额"
        ]
        
        # 创建输出目录
        Path(output).mkdir(parents=True, exist_ok=True)
        
        # 初始化 Agent
        agent = WarehouseAgent()
        
        click.echo("🚀 开始演示查询...")
        
        # 批量处理演示查询
        result = agent.batch_process(demo_queries, output)
        
        # 显示结果
        click.echo(f"\n📊 演示结果:")
        click.echo(f"  总查询数: {result['total_queries']}")
        click.echo(f"  成功查询: {result['successful_queries']}")
        click.echo(f"  失败查询: {result['failed_queries']}")
        
        if 'summary_report' in result:
            click.echo(f"  汇总报告: {result['summary_report']}")
        
        click.echo(f"\n✅ 演示完成！报告保存在: {output}")
        
        # 显示生成的报告文件
        if verbose:
            click.echo("\n📁 生成的文件:")
            for file_path in Path(output).glob("*.pdf"):
                click.echo(f"  - {file_path}")
                
    except Exception as e:
        click.echo(f"❌ 演示失败: {str(e)}")
        if verbose:
            import traceback
            click.echo(traceback.format_exc())
        sys.exit(1)

@cli.command()
@click.option('--api-key', prompt='OpenAI API Key', help='OpenAI API Key')
@click.option('--mode-token', prompt='Mode API Token', help='Mode API Token')
@click.option('--mode-host', default='https://app.mode.com', help='Mode API Host')
@click.option('--output', '-o', default='.env', help='配置文件输出路径')
def setup(api_key: str, mode_token: str, mode_host: str, output: str):
    """设置配置文件"""
    try:
        # 创建配置文件内容
        config_content = f"""# OpenAI API 配置
OPENAI_API_KEY={api_key}

# Mode API 配置
MODE_API_TOKEN={mode_token}
MODE_API_HOST={mode_host}

# 应用配置
DEFAULT_WAREHOUSE=LA
DEFAULT_TIME_RANGE=7
"""
        
        # 写入配置文件
        with open(output, 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        click.echo(f"✅ 配置文件已创建: {output}")
        click.echo("\n📋 配置内容:")
        click.echo(config_content)
        click.echo("\n💡 提示: 请确保配置文件中的 API Key 和 Token 是正确的")
        
    except Exception as e:
        click.echo(f"❌ 配置设置失败: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    cli()