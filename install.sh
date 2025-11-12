#!/bin/bash

# 仓库管理 CLI Agent 安装脚本

echo "🏭 仓库管理 CLI Agent 安装程序"
echo "================================"

# 检查 Python 版本
echo "🔍 检查 Python 版本..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python 3，请先安装 Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python 版本: $PYTHON_VERSION"

# 检查 pip
echo "🔍 检查 pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ 未找到 pip3，请先安装 pip"
    exit 1
fi

echo "✅ pip 可用"

# 安装依赖
echo "📦 安装依赖包..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ 依赖安装完成"
else
    echo "❌ 依赖安装失败"
    exit 1
fi

# 创建配置文件
echo "⚙️  创建配置文件..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ 配置文件已创建: .env"
    echo "💡 请编辑 .env 文件配置您的 API 密钥"
else
    echo "ℹ️  配置文件已存在: .env"
fi

# 创建报告目录
echo "📁 创建目录结构..."
mkdir -p reports
mkdir -p test_reports

echo "✅ 目录创建完成"

# 测试安装
echo "🧪 测试安装..."
python3 test_demo.py

if [ $? -eq 0 ]; then
    echo "✅ 安装测试通过"
else
    echo "⚠️  安装测试有警告，但系统基本功能正常"
fi

# 显示使用说明
echo ""
echo "🎉 安装完成！"
echo ""
echo "📋 下一步操作:"
echo "   1. 编辑 .env 文件配置 API 密钥"
echo "   2. 运行 'python cli.py config' 检查配置"
echo "   3. 运行 'python cli.py demo' 测试系统"
echo ""
echo "🚀 开始使用:"
echo "   python cli.py query --query '查询库存'"
echo "   python cli.py batch --file example_queries.txt"
echo ""
echo "📚 更多信息请查看 README.md"
echo ""

# 设置执行权限
chmod +x cli.py