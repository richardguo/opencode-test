# LLM 配置指南

本系统支持多种LLM服务，只需在 `.env` 文件中配置相应的API地址和模型参数。

## 配置文件位置

在项目根目录下创建 `.env` 文件：

```bash
cp .env.example .env
```

## 必需配置参数

在 `.env` 文件中设置以下参数：

```env
LLM_API_BASE_URL=your_api_endpoint
LLM_API_KEY=your_api_key
LLM_MODEL=your_model_name
```

## 支持的LLM服务

### 1. DeepSeek

```env
LLM_API_BASE_URL=https://api.deepseek.com
LLM_API_KEY=sk-your-deepseek-api-key
LLM_MODEL=deepseek-chat
```

**获取API密钥**：访问 [DeepSeek 官网](https://www.deepseek.com/) 注册并获取API密钥。

**可用模型**：
- `deepseek-chat` - 主要对话模型
- `deepseek-coder` - 代码专用模型

### 2. OpenAI

```env
LLM_API_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-your-openai-api-key
LLM_MODEL=gpt-3.5-turbo
```

**获取API密钥**：访问 [OpenAI 官网](https://platform.openai.com/) 注册并获取API密钥。

**可用模型**：
- `gpt-3.5-turbo` - 主力模型
- `gpt-4` - 高级模型
- `gpt-4-turbo` - 高性能模型

### 3. Azure OpenAI

```env
LLM_API_BASE_URL=https://your-resource-name.openai.azure.com
LLM_API_KEY=your-azure-api-key
LLM_MODEL=gpt-35-turbo
```

**注意事项**：
- 需要在Azure中创建OpenAI服务资源
- 模型名称需要与Azure中部署的模型名称一致

### 4. 其他兼容OpenAI API的服务

任何提供兼容OpenAI API接口的服务都可以使用：

```env
LLM_API_BASE_URL=https://your-custom-endpoint.com/v1
LLM_API_KEY=your-api-key
LLM_MODEL=your-model-name
```

**示例服务**：
- **Claude via Proxy**: 使用兼容OpenAI API的代理服务
- **本地LLM**: 使用Ollama、LocalAI等本地服务
- **其他第三方API**: 提供兼容接口的服务

## 配置优先级

系统按以下优先级查找配置：

1. **环境变量** (`.env` 文件) - **推荐**
2. **配置文件** (`config.yaml`)
3. **默认值**

## 配置验证

配置完成后，可以运行测试脚本验证配置：

```bash
python test_llm_config.py
```

测试脚本会检查：
- ✅ .env 文件是否存在
- ✅ 所有必需参数是否设置
- ✅ 客户端初始化是否成功
- ✅ 配置回退机制是否正常

## 常见问题

### 1. API密钥安全

**问题**：API密钥是否安全？

**解答**：
- `.env` 文件已添加到 `.gitignore`，不会提交到版本控制系统
- 建议定期轮换API密钥
- 不要在代码中硬编码API密钥

### 2. 网络访问

**问题**：无法访问LLM API？

**解答**：
- 检查网络连接
- 确认API端点地址正确
- 检查防火墙设置
- 如需使用代理，可在Python中设置环境变量：
  ```python
  import os
  os.environ['HTTP_PROXY'] = 'http://proxy.example.com:8080'
  os.environ['HTTPS_PROXY'] = 'http://proxy.example.com:8080'
  ```

### 3. 模型选择

**问题**：如何选择合适的模型？

**解答**：
- **速度优先**: 选择 `deepseek-chat`、`gpt-3.5-turbo`
- **质量优先**: 选择 `gpt-4`、`gpt-4-turbo`
- **成本考虑**: 不同模型收费不同，请根据预算选择

### 4. 配置迁移

**问题**：如何从旧配置迁移？

**解答**：
系统向后兼容旧的 `DEEPSEEK_API_KEY` 配置，如果找不到新的LLM配置会自动查找旧配置。

## 示例配置文件

### DeepSeek 示例

```env
# LLM API Configuration
LLM_API_BASE_URL=https://api.deepseek.com
LLM_API_KEY=sk-abc123def456ghi789jkl
LLM_MODEL=deepseek-chat
```

### OpenAI 示例

```env
# LLM API Configuration
LLM_API_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr
LLM_MODEL=gpt-3.5-turbo
```

### 本地Ollama示例

```env
# LLM API Configuration  
LLM_API_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=llama2
```

## 技术支持

如果遇到配置问题：

1. 运行测试脚本：`python test_llm_config.py`
2. 检查日志文件：`logs/` 目录下的日志
3. 查看系统测试：`python test_system.py`

---

*配置指南 v1.0*