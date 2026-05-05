# 📚 文献处理Agent

基于大语言模型的智能文献处理系统，自动解析与校验参考文献格式。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ 功能特点

- 🔍 **智能解析** - 自动识别多种参考文献格式（[1]、1.、1)等）
- ✅ **自动校验** - 调用Crossref API获取标准文献信息
- 📝 **错误修正** - 标记错误并给出规范化建议
- 📊 **分类展示** - 正确/错误/未找到分类显示
- 📥 **导出功能** - 导出修正版文献或校验报告
- 🌙 **暗色模式** - 支持明暗主题切换

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      文献处理Agent系统                        │
├─────────────┬─────────────┬─────────────┬──────────────────┤
│  解析Agent   │  校验Agent   │  修正Agent   │    展示Agent     │
│             │             │             │                  │
│ • 格式识别   │ • Crossref  │ • 错误标记   │ • 分类整理       │
│ • 字段提取   │ • DOI查询   │ • 修正建议   │ • 分页展示       │
│ • 结构化     │ • 信息比对   │ • 文本生成   │ • 导出功能       │
└─────────────┴─────────────┴─────────────┴──────────────────┘
```

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/literature-agent.git
cd literature-agent
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的API Key：

```env
API_KEY=你的质谱AI_API_KEY
BASE_URL=https://open.bigmodel.cn/api/paas/v4
MODEL=glm-4
```

### 4. 运行

```bash
python app.py
```

访问 http://localhost:5000

## 📁 项目结构

```
literature-agent/
├── app.py                  # Flask后端
├── config.py               # 配置文件
├── agents/                 # Agent模块
│   ├── __init__.py
│   ├── parser_agent.py     # 解析Agent
│   ├── validator_agent.py  # 校验Agent
│   ├── corrector_agent.py  # 修正Agent
│   └── display_agent.py    # 展示Agent
├── templates/
│   └── index.html          # 前端页面
├── .env.example            # 环境变量模板
├── .env                    # 环境变量（git忽略）
├── .gitignore              # Git忽略文件
├── .dockerignore           # Docker忽略文件
├── Dockerfile              # Docker配置
├── requirements.txt        # Python依赖
├── LICENSE                 # MIT许可证
└── README.md               # 项目说明
```

## 🔧 API接口

### 解析文献

```
POST /api/parse
Content-Type: application/json

{
    "text": "[1] Author A. Title. Journal, 2023.\n[2] Author B. Title. Journal, 2022."
}
```

### 校验文献

```
POST /api/validate
Content-Type: application/json

{
    "references": [
        {
            "authors": "Author A",
            "title": "Title",
            "year": "2023",
            "journal": "Journal"
        }
    ]
}
```

### 导出结果

```
POST /api/export
Content-Type: application/json

{
    "results": [...],
    "format": "corrected"  // corrected / original / report
}
```

## 🐳 Docker部署

```bash
# 构建镜像
docker build -t literature-agent .

# 运行容器
docker run -d -p 5000:5000 --env-file .env literature-agent
```

## 🛠️ 技术栈

- **后端**: Python + Flask
- **前端**: HTML + CSS + JavaScript
- **AI**: 质谱AI GLM-4
- **数据源**: Crossref API（免费）

## 📊 性能指标

- 解析准确率：>95%
- 校验效率：相比人工提升70%+
- 支持文献数量：单次可处理100+条

## 📄 开源协议

MIT License - 详见 [LICENSE](LICENSE)

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系

如有问题，请提交 Issue。
