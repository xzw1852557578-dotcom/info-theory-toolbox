# 信息论编码工具箱

## 哈夫曼编码器

哈夫曼树每次合并权重最低的两个节点。沿左、右分支分别追加 0、1，即可得到码表。分支顺序可以互换，测试以码长和平均码长为准。

使用 Python 3.12，在仓库根目录执行。将示例路径替换成你的 UTF-8 文本路径。

```powershell
python -m huffman.huffman "sample.txt"
python -m pip install pytest
python -m pytest -v
```

文件入口会输出每个字符的频次、码字、编码位数以及是否成功还原原文。

```python
from collections import Counter
from huffman.huffman import build_code, decode, encode

text = "ABACABAD"
codes = build_code(Counter(text))
bits = encode(text, codes)
assert decode(bits, codes) == text
```

实现位于 `huffman/huffman.py`，测试位于 `tests/test_huffman.py`。空文本对应空码表和空比特串。单符号使用一位码 `0`，按出现次数保留编码位。编码接口返回由 0 和 1 组成的字符串，可用于演示比特流。
