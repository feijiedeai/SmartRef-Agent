"""解析Agent - 负责解析参考文献格式"""

import re
from typing import List, Dict


def parse_references(text: str) -> List[Dict]:
    """
    解析参考文献文本，提取每条文献
    支持格式：[1] 1. 1) 等
    """
    lines = text.strip().split('\n')
    references = []
    current_ref = None

    # 匹配文献编号的正则
    patterns = [
        r'^\[(\d+)\]\s*(.*)',  # [1] 格式
        r'^(\d+)\.\s*(.*)',    # 1. 格式
        r'^(\d+)\)\s*(.*)',    # 1) 格式
    ]

    for line in lines:
        line = line.strip()
        if not line:
            continue

        matched = False
        for pattern in patterns:
            match = re.match(pattern, line)
            if match:
                # 保存上一条文献
                if current_ref:
                    references.append(current_ref)

                # 开始新文献
                ref_id = match.group(1)
                ref_text = match.group(2)
                current_ref = {
                    'id': int(ref_id),
                    'raw_text': ref_text,
                    'full_text': line
                }
                matched = True
                break

        if not matched and current_ref:
            # 续行，追加到当前文献
            current_ref['raw_text'] += ' ' + line
            current_ref['full_text'] += ' ' + line

    # 保存最后一条
    if current_ref:
        references.append(current_ref)

    return references


def extract_fields(ref: Dict) -> Dict:
    """
    从文献文本中提取字段（作者、标题、期刊、年份等）
    使用规则 + AI结合的方式
    """
    text = ref['raw_text']

    # 提取作者（通常在最前面，以逗号或句号结束）
    author_match = re.match(r'^([A-Z][a-z]+(?:\s[A-Z]\.?)*(?:,?\s*(?:and|&)\s*[A-Z][a-z]+(?:\s[A-Z]\.?)*)*)', text)
    authors = author_match.group(1) if author_match else ''

    # 提取年份
    year_match = re.search(r'\b(19|20)\d{2}\b', text)
    year = year_match.group(0) if year_match else ''

    # 提取标题（引号内或斜体内容）
    title_match = re.search(r'["""](.*?)["""]', text)
    title = title_match.group(1) if title_match else ''

    # 提取DOI
    doi_match = re.search(r'(?:doi:?\s*|https?://doi\.org/)(10\.\d{4,}/[^\s,;]+)', text, re.IGNORECASE)
    doi = doi_match.group(1) if doi_match else ''

    # 提取期刊名（通常在年份后面，逗号或句号之间）
    journal = ''
    if year:
        after_year = text[text.index(year) + 4:]
        journal_match = re.match(r'[,.\s]+([^,]+)', after_year)
        if journal_match:
            journal = journal_match.group(1).strip()

    return {
        'authors': authors,
        'year': year,
        'title': title,
        'journal': journal,
        'doi': doi,
        'raw_text': text
    }
