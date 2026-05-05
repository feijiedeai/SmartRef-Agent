"""文献处理Agent - Flask后端"""

import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from agents.parser_agent import parse_references, extract_fields
from agents.validator_agent import validate_references
from agents.corrector_agent import generate_corrections
from agents.display_agent import classify_results, format_summary, format_for_display

# 加载环境变量
load_dotenv()

app = Flask(__name__)
CORS(app)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/parse", methods=["POST"])
def parse():
    """解析参考文献"""
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "请输入参考文献"}), 400

    # 解析文献列表
    references = parse_references(text)

    if not references:
        return jsonify({"error": "未识别到参考文献，请检查格式"}), 400

    # 提取每条文献的字段
    parsed_refs = []
    for ref in references:
        fields = extract_fields(ref)
        parsed_refs.append({
            'id': ref['id'],
            'raw_text': ref['raw_text'],
            'full_text': ref['full_text'],
            **fields
        })

    return jsonify({
        "count": len(parsed_refs),
        "references": parsed_refs
    })


@app.route("/api/validate", methods=["POST"])
def validate():
    """校验参考文献格式"""
    data = request.get_json()
    references = data.get("references", [])

    if not references:
        return jsonify({"error": "没有要校验的文献"}), 400

    # 批量校验格式
    validation_results = validate_references(references)

    # 生成修正建议
    results = []
    for i, ref in enumerate(references):
        validation = validation_results[i]
        correction = generate_corrections(validation)
        results.append({
            'original': ref.get('full_text', ''),
            'status': validation.get('status', 'error'),
            'errors': validation.get('errors', []),
            'suggestions': validation.get('suggestions', []),
            **correction
        })

    # 分类结果
    classified = classify_results(results)
    summary = format_summary(classified)

    return jsonify({
        "results": results,
        "classified": classified,
        "summary": summary
    })


@app.route("/api/display", methods=["POST"])
def display():
    """分页展示结果"""
    data = request.get_json()
    classified = data.get("classified", {})
    page = data.get("page", 1)
    per_page = data.get("per_page", 10)

    paginated = format_for_display(classified, page, per_page)

    return jsonify(paginated)


@app.route("/api/export", methods=["POST"])
def export():
    """导出结果为文本"""
    data = request.get_json()
    results = data.get("results", [])
    format_type = data.get("format", "corrected")  # corrected / original / report

    if format_type == "corrected":
        # 导出修正后的文献
        lines = []
        for i, r in enumerate(results, 1):
            text = r.get('corrected_text', r.get('original', ''))
            lines.append(f"[{i}] {text}")
        content = "\n".join(lines)
        filename = "corrected_references.txt"

    elif format_type == "original":
        # 导出原始文献
        lines = []
        for i, r in enumerate(results, 1):
            lines.append(f"[{i}] {r.get('original', '')}")
        content = "\n".join(lines)
        filename = "original_references.txt"

    else:
        # 导出校验报告
        lines = ["=" * 60, "参考文献校验报告", "=" * 60, ""]
        for i, r in enumerate(results, 1):
            status = r.get('status', 'unknown')
            status_cn = {'correct': '✓ 正确', 'incorrect': '✗ 错误', 'not_found': '? 未找到', 'error': '! 异常'}
            lines.append(f"[{i}] {status_cn.get(status, status)}")
            lines.append(f"    原文: {r.get('original', '')}")
            if r.get('corrections'):
                for c in r['corrections']:
                    lines.append(f"    → {c.get('message', '')}")
            if r.get('corrected_text') and status == 'incorrect':
                lines.append(f"    修正: {r.get('corrected_text', '')}")
            lines.append("")
        content = "\n".join(lines)
        filename = "validation_report.txt"

    return jsonify({
        "content": content,
        "filename": filename
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
