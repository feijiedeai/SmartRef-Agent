"""展示Agent - 分类整理输出结果"""

from typing import Dict, List


def classify_results(results: List[Dict]) -> Dict:
    """
    将结果分类为：正确、错误、未找到、其他格式
    """
    classified = {
        'correct': [],
        'incorrect': [],
        'not_found': [],
        'error': [],
        'total': len(results)
    }

    for i, result in enumerate(results):
        status = result.get('status', 'error')
        item = {
            'index': i + 1,
            'original': result.get('original', ''),
            'status': status,
            'corrections': result.get('corrections', []),
            'corrected_text': result.get('corrected_text', ''),
            'standard': result.get('standard')
        }

        if status == 'correct':
            classified['correct'].append(item)
        elif status == 'incorrect':
            classified['incorrect'].append(item)
        elif status == 'not_found':
            classified['not_found'].append(item)
        else:
            classified['error'].append(item)

    return classified


def format_summary(classified: Dict) -> Dict:
    """
    生成摘要统计
    """
    total = classified['total']
    correct = len(classified['correct'])
    incorrect = len(classified['incorrect'])
    not_found = len(classified['not_found'])
    error = len(classified['error'])

    accuracy = (correct / total * 100) if total > 0 else 0

    return {
        'total': total,
        'correct': correct,
        'incorrect': incorrect,
        'not_found': not_found,
        'error': error,
        'accuracy': round(accuracy, 1)
    }


def format_for_display(classified: Dict, page: int = 1, per_page: int = 10) -> Dict:
    """
    格式化为前端展示数据，支持分页
    """
    # 合并所有结果，按状态排序
    all_items = []
    for status in ['incorrect', 'not_found', 'error', 'correct']:
        all_items.extend(classified[status])

    # 分页
    total = len(all_items)
    total_pages = (total + per_page - 1) // per_page
    start = (page - 1) * per_page
    end = start + per_page
    page_items = all_items[start:end]

    return {
        'items': page_items,
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': total_pages
    }
