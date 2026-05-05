"""修正Agent - 生成格式修正建议"""

from typing import Dict, List
import re


def generate_corrections(validation_result: Dict) -> Dict:
    """
    根据校验结果生成修正建议
    """
    result = {
        'original': validation_result.get('original', ''),
        'status': validation_result.get('status', 'unknown'),
        'corrections': [],
        'corrected_text': ''
    }

    if validation_result['status'] == 'correct':
        result['corrected_text'] = validation_result.get('original', '')
        return result

    # 生成修正建议
    errors = validation_result.get('errors', [])
    suggestions = validation_result.get('suggestions', [])

    for error in errors:
        correction = {
            'type': 'correction',
            'field': error.get('field', ''),
            'message': error.get('message', '')
        }
        result['corrections'].append(correction)

    # 添加AI建议
    for suggestion in suggestions:
        result['corrections'].append({
            'type': 'suggestion',
            'message': suggestion
        })

    # 优先使用AI返回的corrected_text
    corrected_text = validation_result.get('corrected_text', '')
    if corrected_text and corrected_text != validation_result.get('original', ''):
        result['corrected_text'] = corrected_text
    else:
        # 从suggestions中提取修正后的文献
        for suggestion in suggestions:
            if re.match(r'^\[\d+\]', suggestion):
                result['corrected_text'] = suggestion
                break
        
        # 如果没有找到，使用原文
        if not result['corrected_text']:
            result['corrected_text'] = validation_result.get('original', '')

    return result
