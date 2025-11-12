# 仓库管理 CLI Agent

一个基于 Python、LangChain 和 LangGraph 的智能仓库管理命令行工具，使用 DeepSeek API 让仓库工作人员能够使用自然语言查询数据并生成专业的 PDF 报告。

## 功能特性

- 🔍 **自然语言查询**: 使用中文或英文自然语言查询仓库数据
- 🤖 **智能 SQL 生成**: 基于 LangChain 自动将自然语言转换为 SQL 查询
- 📊 **多表数据查询**: 支持 products、inventory、orders 等多表联合查询
- 📄 **PDF 报告生成**: 使用 ReportLab 生成专业的 PDF 数据报告
- 🔄 **工作流管理**: 基于 LangGraph 的智能工作流管理
- ⚡ **批量处理**: 支持批量查询和报告生成
- 🛡️ **错误处理**: 完善的错误处理和用户引导

## 技术栈

- **Python 3.8+**
- **LangChain**: LLM 集成和 SQL 生成
- **LangGraph**: Agent 工作流管理
- **Mode API**: 数据查询执行
- **ReportLab**: PDF 报告生成
- **Click**: 命令行界面

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

复制示例配置文件并设置您的 API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置以下配置：

```env
# DeepSeek API 配置
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_API_BASE=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# Mode API 配置
MODE_API_TOKEN=your_mode_api_token_here
MODE_API_HOST=https://app.mode.com

# 应用配置
DEFAULT_WAREHOUSE=LA
DEFAULT_TIME_RANGE=7
```

或者使用设置命令：

```bash
python cli.py setup
```

### 3. 运行查询

#### 单个查询

```bash
# 使用命令行参数
python cli.py query --query "查询洛杉矶仓库的所有产品库存"

# 或使用快捷方式
python cli.py query -q "显示本周订单状态为 order_issue 的订单"
```

#### 批量查询

```bash
# 使用文件中的多个查询
python cli.py batch --file example_queries.txt

# 或直接指定多个查询
python cli.py batch --queries "查询库存" --queries "查询订单"
```

#### 演示模式

```bash
# 运行演示查询
python cli.py demo
```

## 使用示例

### 基本查询示例

```bash
# 库存查询
python cli.py query -q "查询洛杉矶仓库的所有产品库存"

# 订单查询  
python cli.py query -q "显示本周订单状态为 order_issue 的订单"

# 产品查询
python cli.py query -q "查找价格超过50美元的产品"
```

### 高级用法

```bash
# 详细输出模式
python cli.py query -q "查询库存" --verbose

# 自定义输出目录
python cli.py query -q "查询订单" --output my_reports

# 批量处理文件中的查询
python cli.py batch --file my_queries.txt --output batch_reports
```

## 支持的查询类型

### 库存查询
- 查询特定仓库的库存
- 按库存数量筛选
- 库存预警查询

### 订单查询
- 按状态查询订单
- 按时间范围查询
- 按金额筛选

### 产品查询  
- 产品基本信息查询
- 价格范围查询
- SKU 精确查询

### 综合查询
- 多表联合查询
- 复杂条件组合
- 排序和分组

## 项目结构

```
warehouseDataAgent/
├── cli.py                 # 命令行界面主程序
├── config.py              # 配置管理
├── warehouse_agent.py      # 核心 Agent 类
├── sql_generator.py       # SQL 生成器
├── mode_client.py         # Mode API 客户端
├── pdf_reporter.py        # PDF 报告生成器
├── requirements.txt       # 依赖包列表
├── .env.example           # 环境变量示例
├── example_queries.txt   # 示例查询文件
└── README.md              # 项目说明
```

## 配置说明

### 必需配置

- `DEEPSEEK_API_KEY`: DeepSeek API 密钥，用于自然语言处理
- `DEEPSEEK_API_BASE`: DeepSeek API 服务地址（默认：https://api.deepseek.com）
- `DEEPSEEK_MODEL`: DeepSeek 模型名称（默认：deepseek-chat）
- `MODE_API_TOKEN`: Mode API 访问令牌，用于数据查询
- `MODE_API_HOST`: Mode API 服务地址

### 可选配置

- `DEFAULT_WAREHOUSE`: 默认仓库代码
- `DEFAULT_TIME_RANGE`: 默认查询时间范围（天）

## 开发指南

### 添加新的查询模式

在 `mode_client.py` 中的 `DatabaseSchema` 类添加新的查询模式：

```python
QUERY_PATTERNS = {
    "新查询模式": {
        "description": "查询描述",
        "template": "SQL 查询模板"
    }
}
```

### 自定义 PDF 报告格式

修改 `pdf_reporter.py` 中的样式和布局：

```python
# 添加自定义样式
self.styles.add(ParagraphStyle(
    name='CustomStyle',
    parent=self.styles['Normal'],
    fontSize=12,
    textColor=colors.blue
))
```

### 扩展工作流

在 `warehouse_agent.py` 中修改工作流图：

```python
# 添加新节点
workflow.add_node("new_node", self._new_node)

# 添加边连接
workflow.add_edge("existing_node", "new_node")
```

## 故障排除

### 常见问题

1. **API 密钥错误**
   - 检查 `.env` 文件中的 API 密钥配置
   - 验证密钥是否有访问权限

2. **Mode API 连接失败**
   - 检查网络连接
   - 验证 Mode API 服务状态
   - 检查 API 令牌权限

3. **PDF 生成失败**
   - 检查输出目录权限
   - 验证 ReportLab 安装

### 调试模式

使用 `--verbose` 参数获取详细错误信息：

```bash
python cli.py query -q "测试查询" --verbose
```

## 贡献指南

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 支持

如有问题请提交 Issue 或联系开发团队。