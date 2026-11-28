from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
post = root / '_posts' / '2026-11-28-从火堆边的偶然到熏豆腐干的茶褐色烟熏肉的原理历史与安全一次讲透.md'
text = post.read_text(encoding='utf-8')
lines = text.split('\n')

imgs = re.findall(r'!\[[^\]]*\]\((/assets/images/[^)]+)\)', text)
for im in imgs:
    assert (root / im.lstrip('/')).exists(), f'missing {im}'
print('images:', len(imgs))

refs = set(re.findall(r'\[\[(\d+)\]\]\(#ref-\1\)', text))
defs = set(re.findall(r'<span id="ref-(\d+)"></span>', text))
assert refs == defs, (refs, defs)
print('refs:', len(refs))

assert text.count('$') % 2 == 0, 'dollar mismatch'
assert '单独打开' not in text
assert 'image:' not in text

captions = 0
for i, line in enumerate(lines[:-1]):
    if re.match(r'^!\[[^\]]*\]\([^)]+\)\s*$', line):
        assert lines[i+1].startswith('_图 ') and lines[i+1].endswith('_'), f'bad caption after L{i+1}'
        captions += 1
print('tight captions:', captions)
nums = [int(m.group(1)) for line in lines if (m := re.match(r'^_图 (\d+) 怎么看', line))]
assert nums == list(range(1, len(nums)+1)), nums
print('caption order:', nums)

body = text.split('---', 2)[2]
cn = len(re.findall(r'[\u4e00-\u9fff]', body))
print('Chinese chars:', cn)
print('OK')
