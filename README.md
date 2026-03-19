# LLM API Tester

大模型API连接检测与信息查看工具。

## 功能特性

- **连接测试** - 一键测试 LLM API 是否能正常连接
- **模型列表** - 获取并展示所有可用模型
- **Token余量** - 查询账户 Token 使用情况
- **历史记录** - 自动保存配置信息，方便快速切换
- **美观界面** - 简洁易用的可视化界面

## 支持的API

支持 OpenAI 兼容格式的 API，包括但不限于：

- OpenAI API
- Azure OpenAI
- DeepSeek
- 智谱 AI (GLM)
- 阿里云通义千问
- Claude (通过兼容接口)
- Gemini
- Llama
- Qwen
- 以及其他兼容 OpenAI 格式的 API

## 系统要求

- Windows 操作系统
- 无需安装 Python，直接运行 exe 文件即可

## 快速开始

### 运行程序

1. 下载最新版本的 `LLM_API_Tester.exe`
2. 双击运行程序

### 使用方法

1. 输入 Base URL（例如：`https://api.openai.com/v1`）
2. 输入 API Key
3. 点击相应功能按钮：
   - **测试连接** - 验证 API 是否可访问
   - **获取模型列表** - 查看所有可用模型
   - **查看Token余量** - 查询账户余额信息

## 项目信息

- **开发工具**: Trae SOLO + MiniMax-M2.7
- **界面框架**: Tkinter
- **打包工具**: PyInstaller

## 开源许可

MIT License

## 免责声明

本工具仅供学习和研究使用，请遵守各 API 服务提供商的使用条款。
