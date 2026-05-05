"""目标拆解器 - Flask后端"""

import os
import json
import re
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

app = Flask(__name__)

# AI配置
client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL")
)
MODEL = os.getenv("MODEL", "glm-4")


def ai_decompose_goal(goal: str) -> dict:
    """用AI拆解目标"""
    prompt = f"""你是一个目标拆解专家。请帮用户把目标拆解成可执行的步骤。

用户目标：{goal}

请按以下JSON格式返回：
{{
    "time_cycle": "短期/中期/长期",
    "complexity": "低/中/高",
    "stages": [
        {{
            "name": "阶段名称",
            "actions": ["动作1", "动作2"]
        }}
    ],
    "first_step": "今天要做的第一步"
}}

要求：
1. 拆解成3-5个阶段
2. 每个阶段1-2个具体动作
3. 动作要具体可执行
4. 第一步要小到今天就能开始做"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一个专业的目标规划师，擅长把大目标拆解成小步骤。请只返回JSON，不要其他内容。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )

        content = response.choices[0].message.content
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            return json.loads(json_match.group())
        return None
    except Exception as e:
        print(f"AI调用失败: {e}")
        return None


def fallback_decompose(goal: str) -> dict:
    """规则方式拆解（兜底）"""
    # 简单的关键词匹配
    time_cycle = "中期"
    if any(kw in goal for kw in ["今天", "这周", "明天"]):
        time_cycle = "短期"
    elif any(kw in goal for kw in ["一年", "两年", "长期"]):
        time_cycle = "长期"

    complexity = "中"
    if any(kw in goal for kw in ["学完", "掌握", "准备", "开发"]):
        complexity = "高"

    stages = [
        {"name": "准备阶段", "actions": ["明确目标", "制定计划"]},
        {"name": "执行阶段", "actions": ["按计划推进", "记录进展"]},
        {"name": "完成阶段", "actions": ["检查成果", "总结复盘"]}
    ]

    return {
        "time_cycle": time_cycle,
        "complexity": complexity,
        "stages": stages,
        "first_step": "明确目标"
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/decompose", methods=["POST"])
def decompose():
    data = request.get_json()
    goal = data.get("goal", "").strip()

    if not goal:
        return jsonify({"error": "请输入目标"}), 400

    # 尝试AI拆解
    result = ai_decompose_goal(goal)

    # AI失败则用规则兜底
    if not result:
        result = fallback_decompose(goal)
        result["source"] = "规则"
    else:
        result["source"] = "AI"

    result["today"] = datetime.now().strftime("%Y-%m-%d")

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
