"""目标拆解器 - 主程序（接入AI）"""

import sys
import io
import re
import json
from datetime import datetime, timedelta
from openai import OpenAI
import config

# 设置UTF-8编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 初始化AI客户端
client = OpenAI(
    api_key=config.API_KEY,
    base_url=config.BASE_URL
)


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
            model=config.MODEL,
            messages=[
                {"role": "system", "content": "你是一个专业的目标规划师，擅长把大目标拆解成小步骤。请只返回JSON，不要其他内容。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )

        content = response.choices[0].message.content
        # 提取JSON
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            return json.loads(json_match.group())
        return None
    except Exception as e:
        print(f"   [AI] 调用失败: {e}")
        return None


def analyze_goal(goal: str) -> dict:
    """分析目标（优先用AI，失败用规则）"""
    # 先尝试AI
    print(f"   [AI] 正在分析...")
    ai_result = ai_decompose_goal(goal)

    if ai_result:
        print(f"   [AI] 分析完成")
        return ai_result

    # AI失败，用规则兜底
    print(f"   [规则] 使用本地规则分析...")
    return analyze_goal_by_rules(goal)


def analyze_goal_by_rules(goal: str) -> dict:
    """规则方式分析目标（兜底）"""
    # 时间周期判断
    time_patterns = {
        "短期": ["今天", "今天内", "这周", "本周", "3天", "两天", "明天"],
        "中期": ["一个月", "下个月", "两个月", "三个月", "30天", "60天", "90天", "半年"],
        "长期": ["一年", "两年", "长期", "半年以上"]
    }

    time_cycle = "中期"
    for cycle, keywords in time_patterns.items():
        for kw in keywords:
            if kw in goal:
                time_cycle = cycle
                break

    # 复杂度判断
    complex_keywords = ["学完", "掌握", "准备", "完成", "实现", "开发", "设计", "写"]
    complexity = "高" if any(kw in goal for kw in complex_keywords) else "中"

    return {
        "time_cycle": time_cycle,
        "complexity": complexity,
        "stages": generate_stages(goal, time_cycle, complexity),
        "first_step": "明确目标和标准"
    }


def generate_stages(goal: str, time_cycle: str, complexity: str) -> list:
    """生成拆解阶段（规则方式）"""
    if time_cycle == "短期":
        stages = [
            {"name": "准备阶段", "actions": ["明确具体要求", "准备所需材料"]},
            {"name": "执行阶段", "actions": ["开始核心工作", "完成初稿/初步成果"]},
            {"name": "收尾阶段", "actions": ["检查完善", "交付或完成"]}
        ]
    elif time_cycle == "中期":
        if complexity == "高":
            stages = [
                {"name": "调研阶段", "actions": ["了解整体框架", "收集参考资料"]},
                {"name": "基础阶段", "actions": ["学习核心概念", "完成基础练习"]},
                {"name": "实践阶段", "actions": ["动手做小项目", "总结经验教训"]},
                {"name": "深化阶段", "actions": ["攻克难点", "完善知识体系"]},
                {"name": "输出阶段", "actions": ["整理成果", "分享或应用"]}
            ]
        else:
            stages = [
                {"name": "准备阶段", "actions": ["明确目标和标准", "制定计划"]},
                {"name": "执行阶段", "actions": ["按计划推进", "记录进展"]},
                {"name": "完成阶段", "actions": ["检查成果", "总结复盘"]}
            ]
    else:  # 长期
        stages = [
            {"name": "规划阶段", "actions": ["设定里程碑", "分解年度目标"]},
            {"name": "启动阶段", "actions": ["完成第一个小目标", "建立习惯"]},
            {"name": "推进阶段", "actions": ["定期检查进度", "调整计划"]},
            {"name": "冲刺阶段", "actions": ["集中突破", "完成最终目标"]},
            {"name": "总结阶段", "actions": ["全面复盘", "规划下一步"]}
        ]

    return stages


def get_first_step(result: dict) -> str:
    """获取今天的第一步"""
    if "first_step" in result:
        return result["first_step"]
    if result.get("stages") and result["stages"][0].get("actions"):
        return result["stages"][0]["actions"][0]
    return "开始行动"


def format_output(goal: str, result: dict) -> str:
    """格式化输出"""
    today = datetime.now().strftime("%Y-%m-%d")
    stages = result.get("stages", [])
    first_step = result.get("first_step", "开始行动")

    output = []
    output.append("=" * 50)
    output.append(f"[目标] {goal}")
    output.append(f"[周期] {result.get('time_cycle', '未知')}")
    output.append(f"[复杂度] {result.get('complexity', '未知')}")
    output.append("=" * 50)

    output.append("\n[拆解方案]")
    for i, stage in enumerate(stages, 1):
        output.append(f"\n阶段{i}: {stage['name']}")
        for j, action in enumerate(stage['actions'], 1):
            output.append(f"  {i}.{j} {action}")

    output.append("\n" + "=" * 50)
    output.append(f"[今天] {today}")
    output.append(f"[第1步] {first_step}")
    output.append("=" * 50)

    return "\n".join(output)


def main():
    if len(sys.argv) < 2:
        print("用法: python goal_planner.py \"你的目标\"")
        print("\n示例:")
        print("  python goal_planner.py \"想在下个月内看完两本专业书并写出读书笔记\"")
        print("  python goal_planner.py \"三个月减重5公斤\"")
        print("  python goal_planner.py \"准备下周的年终汇报\"")
        sys.exit(1)

    goal = sys.argv[1]

    print(f"\n[分析] 正在拆解目标...")

    # 分析目标（AI + 规则）
    result = analyze_goal(goal)

    # 输出结果
    print(format_output(goal, result))


if __name__ == "__main__":
    main()
