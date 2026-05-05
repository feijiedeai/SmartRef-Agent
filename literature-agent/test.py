import requests
import json

BASE_URL = "http://localhost:5000"

# 测试文献（故意包含一些格式问题）
text = """[1] Smith J, Doe A. Machine Learning in Healthcare. Nature Medicine, 2023, 29(5): 1234-1240
[2] johnson b, williams c. deep learning fundamentals. mit press, 2022.
[3] 张三, 李四. 自然语言处理综述[J]. 计算机学报, 2021, 44(3): 500-515.
[4] Brown T et al. Language Models are Few-Shot Learners NeurIPS 2020
[5] Vaswani A, Shazeer N. Attention Is All You Need. NIPS, 2017."""

print("=" * 60)
print("文献格式校验测试")
print("=" * 60)

# 1. 测试解析
print("\n[1] 解析测试")
print("-" * 40)
r1 = requests.post(f"{BASE_URL}/api/parse", json={"text": text})
data1 = r1.json()
print(f"解析数量: {data1['count']}")
for ref in data1['references']:
    print(f"  [{ref['id']}] {ref['full_text'][:50]}...")

# 2. 测试格式校验
print("\n[2] 格式校验测试")
print("-" * 40)
r2 = requests.post(f"{BASE_URL}/api/validate", json={"references": data1['references']})
data2 = r2.json()
print(f"校验完成:")
print(f"  总数: {data2['summary']['total']}")
print(f"  正确: {data2['summary']['correct']}")
print(f"  错误: {data2['summary']['incorrect']}")
print(f"  准确率: {data2['summary']['accuracy']}%")

print("\n[3] 详细结果")
print("-" * 40)
for i, result in enumerate(data2['results'], 1):
    status = result['status']
    status_cn = {'correct': '[正确]', 'incorrect': '[错误]'}
    print(f"[{i}] {status_cn.get(status, status)}")
    print(f"    原文: {result['original'][:60]}...")
    if result.get('corrections'):
        for c in result['corrections']:
            print(f"    [!] {c['message']}")
    if result.get('suggestions'):
        for s in result['suggestions']:
            print(f"    [>] {s}")
    print()

print("=" * 60)
print("测试完成!")
print("=" * 60)
