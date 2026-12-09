# v3.3 from v3.2: second judge-panel review (2 Dec 2026). Slide numbers below are v3.2 positions.
# Fixes the demo script, the 6 -> 0 attribution, wording the judge flagged, main-deck footers, an appendix index,
# and moves stale appendix slides into the "Removed slides" section.  Usage: python build/patch_v33.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v3.2.pptx', 'Nagorik-Shathi-APICTA-2026 v3.3.pptx'")
exec(compile(src, 'patch_v24_helpers', 'exec'))

def ptext(s, old, new, whole=True):
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        for p in sh.text_frame.paragraphs:
            t = ''.join(r.text for r in p.runs)
            if old in t and p.runs:
                p.runs[0].text = new if whole else t.replace(old, new)
                for r in p.runs[1:]: r.text = ''
                return True
    raise KeyError((old[:40]))
def footer(s, text): set_text(sources(s), text)
def notes(s, text, add=False):
    tf = s.notes_slide.notes_text_frame; tf.text = (tf.text + '\n\n' if add and tf.text else '') + text
def cell_set(s, row, col, text):
    for sh in s.shapes:
        if sh.has_table:
            c = sh.table.cell(row, col); r = c.text_frame.paragraphs[0].runs
            r[0].text = text
            for x in r[1:]: x.text = ''
            return
GEN = 'Internal evaluation, Sep 2026 (synthetic test sets); product architecture review, Nov 2026.'

# 2 · notes credit
notes(O[2], 'Problem framing from the final whitepaper and PRD. Photo: "The koch lady", Ayman Nakib Badhan, CC BY-SA 4.0, Wikimedia Commons.')
# 3 · title and the correct attribution of 53.9%
retitle(O[3], 'Help exists. Half of poor families get none of it.', 30)
footer(O[3], 'Sources: Finance Division, Social Security Budget Report FY2025-26 (Tk 1,16,731 crore at Tk 125 = US$1; 95 programmes); '
             'government taskforce analysis of HIES 2022, as reported by The Daily Star (53.9%).')
_f = sources(O[3]); _f.top = Inches(6.82); _f.height = Inches(0.6)
for _sh in O[3].shapes:
    if _sh.has_text_frame and _sh.text_frame.text.startswith('Photo:'): _sh.top = Inches(6.5); set_size(_f, 8.5)
# 4 · helper wording
ptext(O[4], 'Works with a helper at a Digital Centre', 'With a helper; operator mode in Q1 2027')
# 5 · headline, myScheme languages, our own row
retitle(O[5], 'Others need a form or a field worker. We start from your story.', 24)
cell_set(O[5], 1, 2, 'English, Hindi, others (machine-translated)')
cell_set(O[5], 6, 5, 'Yes, or with any helper')
footer(O[5], 'Sources: myscheme.gov.in (Government of India; PIB, Sep 2022, and the site\'s own language pages); MIT Solve listing for Haqdarshak; '
             'Family Card press coverage, March 2026; UNDP Bangladesh (2025) for 333 and Digital Centres. Comparison by the team.')
# 6 · the fair comparison: 6 -> 0, same rule engine
ptext(O[6], '14 → 0', '6 → 0')
ptext(O[6], 'false "you may be eligible" verdicts', 'Same rule engine in every test. With typed questions instead of free reading, false '
      '"you may be eligible" verdicts fell from 6 to 0 (keyword matching: 14). 1,160 synthetic verdicts.')
for sh in O[6].shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith('Same rule engine'): sh.top = Inches(3.1); sh.height = Inches(1.6); set_size(sh, 11)
footer(O[6], GEN)
# 7 · one demo script, matching slide 8 and the engine
for old, new in [('In Bangla: "My husband died', 'In Bangla: "My husband died. I have three children. What help can I get?"'),
                 ('Widowed, three children, low income', 'Widowed, three children. Income not stated, so it asks: "What is your monthly income?"'),
                 ('Widow allowance: may be eligible', 'She says "about 800 taka". Under Tk 12,000 a year, so: may be eligible, each condition ticked.')]:
    ptext(O[7], old, new)
footer(O[7], 'Demo persona from the seeded test data. Plan B: local build. Plan C: recorded video of the same run.')
# 8 · recap matches the demo
ptext(O[8], 'Asks “What is your monthly income?”, then decides.', 'Asks “What is your monthly income?”. “About 800 taka” → may be eligible.')
footer(O[8], GEN)
# 9 · highlight the AI-to-AI pair
bars = sorted([sh for sh in O[9].shapes if sh.shape_type == 1 and inch(sh.width) > 1.4 and inch(sh.width) < 1.6], key=lambda b: b.left)
if len(bars) >= 3:
    bars[0].fill.fore_color.rgb = rgb('E6E0D2'); bars[1].fill.fore_color.rgb = rgb(TERRA)
ptext(O[9], 'Keyword patterns', 'Keyword matching (context)')
# 10 · projection-friendly: only the bold answers on screen, detail in the notes
detail = []
for sh in O[10].shapes:
    if sh.has_text_frame and len(sh.text_frame.paragraphs) == 2 and inch(sh.left) > 5:
        p2 = sh.text_frame.paragraphs[1]; detail.append(sh.text_frame.paragraphs[0].text + ': ' + p2.text)
        p2._p.getparent().remove(p2._p)
        for r in sh.text_frame.paragraphs[0].runs: r.font.size = Pt(15)
notes(O[10], 'Detail for each design answer:\n' + '\n'.join(detail))
footer(O[10], 'Sources: product design system (Bhorosha v1.0); internal accessibility tests; product architecture review, Nov 2026.')
# 11 · tense
ptext(O[11], 'are verified first.', 'will be verified first (Q1 2027).', whole=False)
footer(O[11], 'Sources: product architecture review, Nov 2026; internal status note, 30 Nov 2026 (59 services, 0 officer-verified).')
# 12 · approved rules only
ptext(O[12], 'Rule engine: every rule of every programme; no text input', 'Rule engine: every approved rule; no text input')
footer(O[12], 'Sources: product architecture review, Nov 2026 (current system, target design, migration phases). PayNext DC (Dhaka) and DR (Jashore): product owner, 2 Dec 2026.')
# 13 · confirm release status
notes(O[13], 'Before Jakarta: confirm the Google Play release track matches "controlled release", and fill users, checks and revenue from Play Console.', add=True)
# 14 · units, unlaunched module, market value
ptext(O[14], 'programme owners', 'programmes, run by [N] ministries and divisions')
ptext(O[14], 'Fee for the budget-transparency module', 'Fee for the budget-transparency module (built, not launched)')
notes(O[14], 'Once prices exist, say one total: "Paying market at list price: Tk [X] a year."', add=True)
# 15 · name the first market
ptext(O[15], 'the evidence contract and rule engine stay the same', 'the evidence contract and rule engine stay the same; each country adds a rule pack and a '
      'language pack. First candidate: a Bangla-speaking market, where the language pack already exists [TEAM TO NAME].', whole=True)
footer(O[15], 'Sources: product architecture review, Nov 2026. Quarter targets are proposed and to be confirmed by the team.')
# 16 · eligibility source
footer(O[16], 'APICTA eligibility (Operations Manual 4.1, 2023, p.14): company locally registered with at least 51% local shareholding; '
              'at least 51% of development done in the member economy. Team details: [TEAM TO SUPPLY].')
# appendix fixes
retitle(O[39], 'Fix the rules first, then move the infrastructure', 26)
notes(O[39], 'Phase dates: [TO CONFIRM].', add=True)
ptext(O[47], 'Every amount and condition is tied to its official source', 'Tied to its official source; unverified until an officer confirms it.')
ptext(O[48], 'Trust & Remedy (remedy planned)', 'Trust & Remedy')
ptext(O[79], 'They need status checks.', 'The first programmes we verify.', whole=False)
for sh in list(O[82].shapes):
    if sh.shape_type == 1 and inch(sh.left) > 9.7 and 1.5 < inch(sh.top) < 5.6: remove(sh)
for sh in O[82].shapes:
    if sh.has_text_frame and 'photo vs caption' in sh.text_frame.text:
        for p in sh.text_frame.paragraphs:
            t = ''.join(r.text for r in p.runs).replace(' (photo vs caption)', '').replace('(photo vs caption)', '')
            if p.runs: p.runs[0].text = t; [setattr(r, 'text', '') for r in p.runs[1:]]

# ---- reorder: appendix by topic, stale slides to the removed section ----
STALE = [63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 74, 76, 80]
APPX = list(range(19, 63)) + [75, 73, 77, 78, 79, 81, 82, 83, 84, 85]
ORDER = [O[i] for i in range(1, 19)] + [O[i] for i in APPX] + [O[86]] + [O[i] for i in STALE] + [O[i] for i in range(87, 119)]
assert len(ORDER) == len(prs.slides)
lst = prs.slides._sldIdLst; els = [sid_of(s) for s in ORDER]
for e in els: lst.remove(e)
for e in els: lst.append(e)
pos = {id(s._element): i for i, s in enumerate(prs.slides, 1)}
P = lambda n: pos[id(O[n]._element)]
GROUPS = [('Evidence', 19, 29), ('Safety and reliability', 30, 33), ('Architecture and security', 34, 45),
          ('Features and UX', 46, 75), ('Market and business', 73, 81), ('History and risks', 82, 85)]
lines = []
for name, a, b in GROUPS:
    idx = [P(n) for n in APPX if (a <= n <= b) or (name == 'Features and UX' and n == 75)]
    if name == 'Market and business': idx = [P(n) for n in (73, 77, 78, 79, 81)]
    if name == 'Features and UX': idx = [P(n) for n in list(range(46, 63)) + [75]]
    lines.append((name, f'{min(idx)}–{max(idx)}'))
s = O[18]
for k, (name, rng) in enumerate(lines):
    y = 2.0 + k * 0.72
    tb(s, 0.89, y, 6.0, 0.5, name, 20, DEEP, True, anchor=M)
    tb(s, 7.0, y, 2.5, 0.5, rng, 20, GREEN, True, PP_ALIGN.RIGHT, M)
    connector(s, 0.89, y + 0.62, 9.5, y + 0.62, LINE, 0.75)
retitle(s, 'Appendix: where to find the answer', 32)
footer(s, f'Main deck: slides 1 to 17. Removed slides (not for presentation): {P(86)} onwards.')
for i, sl in enumerate(prs.slides, 1):
    for sh in sl.shapes:
        if sh.has_text_frame and inch(sh.left) > 11.6 and inch(sh.top) > 6.85 and sh.text_frame.text.strip().isdigit():
            set_text(sh, str(i))
prs.save(OUT); print('saved', OUT, len(prs.slides), lines)
