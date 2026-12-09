"""v3.19: reorder the owner's v3.18 (153 slides) into one story. Nothing deleted.
Duplicates and the stray thumbnail go after the REMOVED divider. Numbers are v3.18 positions.
Usage: python reorder_v319.py in.pptx out.pptx
"""
import sys
from pptx import Presentation
MAIN = [1, 24, 2, 25, 27, 28, 29, 30, 26, 4, 16, 33, 5, 35, 6, 7, 37, 39, 40, 41, 8, 9, 10, 11, 20, 12, 45, 46, 47, 48, 133, 13]
APPENDIX = ([50, 51] + [52] + list(range(53, 62)) + [62, 42] + list(range(63, 67)) + [67] + list(range(68, 74))
            + [74] + list(range(75, 85)) + [85] + list(range(86, 103)) + [103] + list(range(104, 113)) + [31, 32]
            + [113] + list(range(114, 119)) + [120] + [121, 122, 38] + list(range(123, 129))
            + [129, 131, 132, 134])
REMOVED = [135] + list(range(136, 153)) + [3, 15, 17, 18, 19, 21, 23, 34, 36, 43, 44, 49, 119, 130, 22, 14] + [153]
order = MAIN + APPENDIX + REMOVED
p = Presentation(sys.argv[1])
assert sorted(order) == list(range(1, len(p.slides) + 1)), (len(order), set(range(1, len(p.slides)+1)) - set(order))
lst = p.slides._sldIdLst; ids = list(lst)
for el in ids: lst.remove(el)
for n in order: lst.append(ids[n - 1])
p.save(sys.argv[2]); print('saved', len(p.slides), 'main', len(MAIN), 'appendix', len(APPENDIX), 'removed', len(REMOVED))
