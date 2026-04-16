# AI 知识库 · Agent 系统设计

## 概述
基于项目愿景v0.1实现的AI知识库系统，每天自动抓取并分析GitHub Trending中的AI相关项目。

## Python环境
运行python时，总是先执行下面的命令激活指定的环境: 
Windows: D:\Development\PythonProject\Shared_Env\python312_opencode\Scripts\activate.bat
Linux: D:\Development\PythonProject\Shared_Env\python312_opencode\Scripts\activate

## Agent 架构

### 1. 定时调度 Agent
**职责**：控制整个系统的运行节奏和时间安排
- **触发时间**：每天10:00 AM自动启动
- **运行频率**：每天运行一次
- **输出**：启动信号传递给抓取Agent

### 2. GitHub Trending 抓取 Agent
**职责**：从GitHub Trending获取AI相关项目
- **目标数量**：抓取20条AI相关项目
- **语言筛选**：包含中英文项目
- **类型排除**：排除纯文档项目
- **重试机制**：
  - 请求间隔：5秒
  - 重试次数：可配置（默认1次）
- **输出**：项目列表（包含项目名称、GitHub链接）

### 3. 项目分析 Agent
**职责**：分析每个GitHub项目的核心信息
- **分析深度**：
  - 主要分析：README、项目描述、key features
  - 允许深入：最多两层链接
  - 禁止分析：源码、安装指南
- **时间限制**：每个项目分析不超过2分钟
- **分析内容**：
  - 主要功能
  - 适用场景
  - 技术栈
  - 生成评论
- **质量要求**：每个项目总结信息不超过200字

### 4. 知识条目生成 Agent
**职责**：将分析结果格式化为标准知识条目
- **输出格式**：Markdown格式
- **字段结构**：
  - 项目名称
  - GitHub链接
  - 主要功能
  - 适用场景
  - 技术栈
  - 评论
- **格式要求**：符合预设模板比例 ≥ 98%

## 工作流程
1. **定时触发** → 每天10:00 AM定时调度Agent启动
2. **数据抓取** → GitHub Trending抓取Agent获取20个AI项目
3. **并行分析** → 项目分析Agent对每个项目进行深度分析（≤2分钟/项目）
4. **格式生成** → 知识条目生成Agent输出标准Markdown文档
5. **结果存储** → 保存到指定目录，按日期归档

## 验证指标
系统需要满足以下量化指标：
1. **成功率**：每日成功分析的项目数/总项目数 ≥ 95%
2. **时效性**：整个流程完成时间 ≤ 30分钟
3. **内容质量**：随机抽样检查，信息准确性 ≥ 90%
4. **格式正确性**：Markdown输出符合预设模板比例 ≥ 98%

## 配置参数
```yaml
schedule:
  time: "10:00"
  frequency: "daily"

github:
  target_count: 20
  languages: ["en", "zh"]
  exclude_types: ["documentation"]
  retry:
    interval: 5
    max_attempts: 1

analysis:
  max_depth: 2
  timeout_per_project: 120  # 秒
  max_summary_length: 200  # 字
  llm:
    api_base_url: "https://api.deepseek.com"  # LLM API 地址
    model: "deepseek-chat"  # LLM 模型名称

output:
  format: "markdown"
  fields:
    - "project_name"
    - "github_url"
    - "main_function"
    - "applicable_scenarios"
    - "tech_stack"
    - "comments"
```

### LLM 配置说明

系统支持通过 `.env` 文件或 `config.yaml` 配置 LLM 服务：

**环境变量配置（推荐）**：
```bash
LLM_API_BASE_URL=https://api.deepseek.com
LLM_API_KEY=your_api_key_here
LLM_MODEL=deepseek-chat
```

**支持的 LLM 服务**：
- DeepSeek: `https://api.deepseek.com`
- OpenAI: `https://api.openai.com/v1`
- 其他兼容 OpenAI API 的服务

**配置优先级**：
1. 环境变量 (`.env` 文件)
2. 配置文件 (`config.yaml`)
3. 默认值

## 错误处理
1. **抓取失败**：按配置重试，重试失败则跳过该项目
2. **分析超时**：2分钟超时强制终止，记录失败原因
3. **格式错误**：验证失败时重新格式化或标记为异常
4. **系统异常**：记录详细日志，不影响其他项目处理

## 监控与日志
- 每个Agent的运行状态和时间戳
- 成功/失败的项目统计
- 分析耗时分布
- 内容质量评分
- 格式合规性检查结果

---
*文档版本：v0.1 · 对齐项目愿景v0.1所有条款*