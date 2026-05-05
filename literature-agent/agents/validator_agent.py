"""校验Agent - 基于GB/T 7714-2015标准校验文献格式"""

import re
import json
from typing import Dict, List
from openai import OpenAI
import config

# 初始化AI客户端
client = OpenAI(
    api_key=config.API_KEY,
    base_url=config.BASE_URL
)

# GB/T 7714-2015 文献类型标识
DOC_TYPES = {
    'M': '专著',
    'J': '期刊',
    'C': '论文集',
    'D': '学位论文',
    'R': '报告',
    'N': '报纸',
    'S': '标准',
    'P': '专利',
    'EB/OL': '电子文献'
}


def validate_format(reference: Dict) -> Dict:
    """
    校验单条文献格式是否符合GB/T 7714-2015
    """
    result = {
        'original': reference.get('full_text', ''),
        'status': 'unknown',
        'errors': [],
        'suggestions': [],
        'doc_type': ''
    }

    # 使用 full_text（包含序号）进行校验
    text = reference.get('full_text', '') or reference.get('raw_text', '')

    # 规则检查
    rule_errors, doc_type = check_by_rules(text)
    result['errors'].extend(rule_errors)
    result['doc_type'] = doc_type

    # AI深度分析
    ai_result = check_by_ai(text)
    if ai_result:
        result['errors'].extend(ai_result.get('errors', []))
        result['suggestions'].extend(ai_result.get('suggestions', []))
        # 保存AI返回的corrected_text
        if ai_result.get('corrected_text'):
            result['corrected_text'] = ai_result['corrected_text']

    # 判断状态
    result['status'] = 'correct' if not result['errors'] else 'incorrect'

    return result


def check_by_rules(text: str) -> tuple:
    """
    基于GB/T 7714-2015规则检查
    返回：(错误列表, 文献类型)
    """
    errors = []
    doc_type = ''

    # 1. 检查序号格式 [1] [2] [3] 等
    if not re.match(r'^\[\d+\]\s*', text):
        errors.append({
            'type': '格式',
            'field': '序号',
            'message': '序号格式应为 [1] [2] [3] ...'
        })

    # 2. 识别文献类型标识 [M] [J] [C] 等（在序号之后）
    # 先去掉序号部分
    text_after_ref = re.sub(r'^\[\d+\]\s*', '', text)
    
    # 在剩余文本中查找文献类型标识
    type_match = re.search(r'\[([A-Z](?:/[A-Z]+)?)\]', text_after_ref)
    if type_match:
        doc_type = type_match.group(1)
        if doc_type not in DOC_TYPES:
            errors.append({
                'type': '格式',
                'field': '文献类型',
                'message': f'文献类型标识 [{doc_type}] 不在标准范围内，应为 {", ".join(DOC_TYPES.keys())}'
            })
    else:
        errors.append({
            'type': '格式',
            'field': '文献类型',
            'message': '缺少文献类型标识，如 [M] [J] [C] 等'
        })

    # 3. 检查作者格式
    # GB/T 7714-2015：姓前名后（缩写），首字母大写
    # 正确格式：Smith J, Doe A, 张三
    # 错误格式：smith j（全小写）, SMITH（全大写无名缩写）
    author_pattern = r'^\[\d+\]\s*(.+?)(?=\.\s*[^A-Z])'
    author_match = re.match(author_pattern, text)
    if author_match:
        author_str = author_match.group(1).strip()
        # 检查作者名格式
        authors = author_str.split(',')
        for author in authors:
            author = author.strip()
            # 跳过 "et al" 和 "等"
            if author.lower() in ['et al', '等']:
                continue
            # 英文作者检查
            if re.match(r'^[A-Za-z]', author):
                # GB/T 7714-2015：姓前名后，首字母大写
                # 正确：Smith J, Doe A, Van Der Berg A
                # 错误：smith j（全小写）
                if re.match(r'^[a-z]', author):
                    # 全小写，如 smith j
                    errors.append({
                        'type': '格式',
                        'field': '作者',
                        'message': f'作者 "{author}" 不应全小写，应为 "Smith J" 格式（姓前名后，首字母大写）'
                    })
                elif re.match(r'^[a-z]', author):
                    # 全小写，如 smith j
                    errors.append({
                        'type': '格式',
                        'field': '作者',
                        'message': f'作者 "{author}" 不应全小写，应为 "Smith J" 格式'
                    })

    # 4. 检查标点符号
    # 题名后应有句点
    if not re.search(r'\.\s', text):
        errors.append({
            'type': '格式',
            'field': '标点',
            'message': '题名后应有句点 "." 分隔'
        })

    # 5. 检查文献类型标识后的格式
    if doc_type in ['M', 'J', 'C', 'D', 'R', 'N', 'S', 'P']:
        # 检查是否有方括号包围的类型标识
        if not re.search(r'\[' + re.escape(doc_type) + r'\]', text):
            errors.append({
                'type': '格式',
                'field': '文献类型',
                'message': f'文献类型标识应为 [{doc_type}] 格式'
            })

    # 6. 检查专著格式 [M]
    if doc_type == 'M':
        # 应包含：出版地: 出版社, 年份
        if not re.search(r'[A-Za-z\u4e00-\u9fff]+:\s*[A-Za-z\u4e00-\u9fff]+,\s*\d{4}', text):
            errors.append({
                'type': '格式',
                'field': '出版信息',
                'message': '专著格式应为：出版地: 出版社, 年份'
            })

    # 7. 检查期刊格式 [J]
    if doc_type == 'J':
        # 应包含：年, 卷(期): 页码
        if not re.search(r'\d{4},\s*\d+\(\d+\):\s*\d+', text):
            errors.append({
                'type': '格式',
                'field': '卷期页码',
                'message': '期刊格式应为：年, 卷(期): 起止页码'
            })

    return errors, doc_type


def check_by_ai(text: str) -> Dict:
    """
    使用AI深度分析GB/T 7714-2015格式
    """
    prompt = f"""你是参考文献格式专家，精通GB/T 7714-2015国家标准。

请检查以下文献是否符合GB/T 7714-2015格式，并直接给出修正后的完整文献。

文献：{text}

GB/T 7714-2015核心规则：
1. 序号：[1] [2] [3] 方括号+数字
2. 作者：姓前名后，名可缩写（如 Smith J, Doe A），中文作者用全名（张三, 李四）
3. 文献类型标识：[M]专著 [J]期刊 [C]论文集 [D]学位论文 [R]报告 [N]报纸 [S]标准 [P]专利 [EB/OL]电子文献
4. 期刊格式：[序号] 作者. 题名[J]. 期刊名, 年, 卷(期): 页码.
5. 专著格式：[序号] 作者. 书名[M]. 出版地: 出版社, 年份.
6. 学位论文：[序号] 作者. 题名[D]. 出版地: 学校, 年份.
7. 会议论文：[序号] 作者. 题名[C]//会议名. 出版地: 出版社, 年: 页码.

重要说明：
- 英文作者名可以缩写，如 "Smith J" 是正确的，不需要写全名 "Smith John"
- 中文作者名用全名，如 "张三, 李四"
- 标点符号用英文半角

请返回JSON格式：
{{
    "errors": [
        {{"type": "格式类型", "field": "字段名", "message": "具体问题描述"}}
    ],
    "suggestions": ["修正建议1", "修正建议2"],
    "corrected_text": "修正后的完整文献（保留原序号）"
}}

重要：
1. corrected_text 必须是修正后的完整文献，保留原序号
2. 如果格式正确，errors为空数组，corrected_text与原文相同
3. 不要错误地将缩写名改为全名，Smith J 是正确的格式"""

    try:
        response = client.chat.completions.create(
            model=config.MODEL,
            messages=[
                {"role": "system", "content": "你是GB/T 7714-2015参考文献格式专家。请只返回JSON，不要其他内容。英文作者名可以缩写（如Smith J），不要错误地要求全名。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=800
        )

        content = response.choices[0].message.content
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            return json.loads(json_match.group())
    except Exception as e:
        print(f"AI校验失败: {e}")

    return None


def validate_references(references: List[Dict]) -> List[Dict]:
    """
    批量校验文献格式
    """
    results = []
    for ref in references:
        result = validate_format(ref)
        results.append(result)
    return results
