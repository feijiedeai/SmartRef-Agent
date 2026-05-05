# 🎯 目标拆解器

把模糊目标变成今天就能做的第一步。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ 功能特点

- 🤖 AI智能拆解目标
- 📝 生成3-5个阶段，每个阶段1-2个动作
- 🎯 直接告诉你今天做什么
- 💾 本地历史记录
- 📥 导出Markdown
- 🌙 暗色模式
- 🔒 API Key安全存储

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/goal-planner.git
cd goal-planner
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API Key

复制模板并填入你的API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
API_KEY=你的质谱AI_API_KEY
BASE_URL=https://open.bigmodel.cn/api/paas/v4
MODEL=glm-4
```

> 💡 质谱AI申请地址: https://open.bigmodel.cn/

### 4. 运行

```bash
python app.py
```

访问 http://localhost:5000

## 📁 项目结构

```
goal-planner/
├── app.py              # Flask后端
├── templates/
│   └── index.html      # 网页前端
├── .env.example        # 环境变量模板
├── .env                # 环境变量（git忽略）
├── .gitignore          # Git忽略文件
├── requirements.txt    # Python依赖
├── LICENSE             # MIT许可证
└── README.md           # 项目说明
```

## 🔧 API接口

### 拆解目标

```
POST /api/decompose
Content-Type: application/json

{
    "goal": "三个月减重5公斤"
}
```

**响应：**

```json
{
    "time_cycle": "中期",
    "complexity": "中",
    "stages": [
        {
            "name": "准备阶段",
            "actions": ["记录当前体重", "制定饮食计划"]
        }
    ],
    "first_step": "今天开始记录所有摄入的食物",
    "today": "2026-05-05",
    "source": "AI"
}
```

## 🐳 Docker部署

```bash
# 构建镜像
docker build -t goal-planner .

# 运行容器
docker run -d -p 5000:5000 --env-file .env goal-planner
```

## 🛠️ 技术栈

- **后端**: Python + Flask
- **前端**: HTML + CSS + JavaScript
- **AI**: 质谱AI GLM-4
- **存储**: LocalStorage (历史记录)

## 📄 开源协议

MIT License - 详见 [LICENSE](LICENSE)

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系

如有问题，请提交 Issue。
