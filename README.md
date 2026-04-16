# AI Knowledge Base System

自动抓取并分析GitHub Trending中AI相关项目的知识库系统。

## 项目概述

这个系统每天自动从GitHub Trending抓取20个AI相关项目，使用DeepSeek AI模型分析每个项目的核心信息，并生成结构化的Markdown知识条目。

## 主要功能

- **定时调度**：每天10:00 AM自动运行
- **智能抓取**：从GitHub Trending获取AI相关项目（中英文）
- **深度分析**：分析项目的主要功能、适用场景、技术栈等
- **自动生成**：输出格式化的Markdown知识条目
- **质量控制**：保证分析结果的准确性和格式的规范

## 项目结构

```
opencode-test/
├── agents/                    # Agent模块
│   ├── __init__.py
│   ├── scheduler_agent.py     # 定时调度Agent
│   ├── github_fetcher_agent.py    # GitHub抓取Agent
│   ├── project_analyzer_agent.py  # 项目分析Agent
│   └── entry_generator_agent.py   # 知识条目生成Agent
├── config/                    # 配置模块
│   ├── __init__.py
│   ├── config.yaml           # 配置文件
│   └── config_manager.py     # 配置管理器
├── utils/                     # 工具模块
│   ├── __init__.py
│   ├── logger.py             # 日志工具
│   └── deepseek_client.py    # DeepSeek API客户端
├── output/                    # 输出目录
│   └── ai_projects_YYYYMMDD_HHMMSS.md
├── specs/                     # 规格文档
│   └── project-vision.md
├── logs/                      # 日志目录
├── main.py                    # 主程序入口
├── requirements.txt           # 依赖列表
├── AGENTS.md                 # Agent设计文档
└── README.md                 # 项目说明
```

## 安装

1. 克隆仓库：
```bash
git clone <repository-url>
cd opencode-test
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 配置环境变量：
创建 `.env` 文件并设置LLM API配置：

```bash
# LLM API 配置
LLM_API_BASE_URL=https://api.deepseek.com    # API地址
LLM_API_KEY=your_api_key_here               # API密钥（必需）
LLM_MODEL=deepseek-chat                     # 模型名称

# 备用配置（向后兼容）
# DEEPSEEK_API_KEY=your_api_key_here
```

支持的LLM服务：
- **DeepSeek**: `LLM_API_BASE_URL=https://api.deepseek.com`, `LLM_MODEL=deepseek-chat`
- **OpenAI**: `LLM_API_BASE_URL=https://api.openai.com/v1`, `LLM_MODEL=gpt-3.5-turbo` 或 `gpt-4`
- **其他兼容OpenAI API的服务**: 只需配置对应的 `LLM_API_BASE_URL` 和 `LLM_MODEL`

## 使用方法

### 立即运行模式
系统立即运行一次完整的分析流程：

```bash
python main.py --mode immediate
```

### 定时调度模式
系统在每天10:00 AM自动运行：

```bash
python main.py --mode scheduled
```

### 配置检查
检查LLM配置是否正确：

```bash
python main.py --check-config
```

### 测试配置
运行详细的LLM配置测试：

```bash
python test_llm_config.py
```

### 系统测试
运行完整的系统功能测试：

```bash
python test_system.py
```

## 配置说明

主要配置文件为 `config/config.yaml`：

```yaml
schedule:
  time: "10:00"              # 运行时间
  frequency: "daily"          # 运行频率

github:
  target_count: 20           # 抓取项目数量
  languages: ["en", "zh"]     # 语言筛选
  exclude_types: ["documentation"]  # 排除类型
  retry:
    interval: 5              # 重试间隔（秒）
    max_attempts: 1          # 最大重试次数

analysis:
  max_depth: 2                # 分析深度
  timeout_per_project: 120    # 单个项目分析超时（秒）
  max_summary_length: 200     # 最大总结字数

output:
  format: "markdown"          # 输出格式
  directory: "./output"       # 输出目录
  fields:                     # 输出字段
    - "project_name"
    - "github_url"
    - "main_function"
    - "applicable_scenarios"
    - "tech_stack"
    - "comments"

validation:
  success_rate: 0.95         # 成功率要求
  time_limit_minutes: 30     # 时间限制
  content_quality: 0.90      # 内容质量要求
  format_compliance: 0.98    # 格式合规要求
```

## 输出格式

系统生成的Markdown知识条目包含以下字段：

- **项目名称**: GitHub项目名称
- **GitHub链接**: 项目主页链接
- **主要功能**: 项目的核心功能描述
- **适用场景**: 项目适用的使用场景
- **技术栈**: 项目使用的主要技术
- **评论**: AI生成的项目评价

## 性能指标

系统需满足以下验证指标：

- **成功率**: ≥95% 的项目成功分析
- **时效性**: 整个流程完成时间 ≤30分钟
- **内容质量**: 信息准确性 ≥90%
- **格式正确性**: Markdown输出符合预设模板比例 ≥98%

## 日志和监控

系统提供详细的日志记录：

- 每个Agent的运行状态和时间戳
- 成功/失败的项目统计
- 分析耗时分布
- 内容质量评分
- 格式合规性检查结果

日志文件存储在 `logs/` 目录中，按组件和日期分类。

## 故障处理

1. **抓取失败**: 按配置重试，重试失败则跳过该项目
2. **分析超时**: 2分钟超时强制终止，记录失败原因
3. **格式错误**: 验证失败时重新格式化或标记为异常
4. **系统异常**: 记录详细日志，不影响其他项目处理

## 注意事项

1. **配置LLM服务**：必须在 `.env` 文件中配置以下3个参数
   - `LLM_API_BASE_URL`: API地址（如 https://api.deepseek.com）
   - `LLM_API_KEY`: API密钥（必需）
   - `LLM_MODEL`: 模型名称（如 deepseek-chat）

2. 确保网络连接正常，能访问GitHub和LLM API

3. 注意GitHub的API速率限制，避免频繁请求

4. API密钥需要妥善保管，不要泄露到版本控制系统

5. 定期检查日志文件，监控系统运行状态

6. 支持的LLM服务：
   - DeepSeek, OpenAI 或兼容OpenAI API的服务
   - 只需在 `.env` 文件中配置相应的API地址和模型名称即可

## 开发和贡献

本项目严格遵循 `specs/project-vision.md` 和 `AGENTS.md` 中的设计规范。

## 许可证

MIT License

---

*文档版本：v0.1 · 对齐项目愿景v0.1所有条款*