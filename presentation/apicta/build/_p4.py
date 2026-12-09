def patch(p, rep):
    s = open(p, encoding='utf8').read()
    for a, b in rep:
        assert a in s, (p, a[:90]); s = s.replace(a, b)
    open(p, 'w', encoding='utf8').write(s)
patch('qa_check.py', [
 (r"TOKEN = re.compile(r'(?<![A-Za-z@§#/\\._\d−\-])(\d+(?:\.\d+){2,}|\d[\d,]*(?:\.\d+)?)(?![A-Za-z\d_])')",
  r"TOKEN = re.compile(r'(?<![A-Za-z@§#/\\._\d−\-])(\d+(?:\.\d+){2,}|\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![A-Za-z\d_])')"),
 ("t = re.sub(r'\\b\\d{1,2}(?:–\\d{1,2})? ' + MONTHS + r'(?: \\d{4})?', ' ', t)", "t = re.sub(r'(?i)\\b\\d{1,2}(?:–\\d{1,2})? ' + MONTHS + r'(?: \\d{4})?', ' ', t)"),
])
patch('ledger.js', [
 ("claim: '40.8% of people aged 5+ did not use the internet in Apr-Jun 2026 (100% minus 59.2%)', figures: ['40.8']", "claim: '40.8% of people aged 5+ did not use the internet in Apr-Jun 2026 (100% minus 59.2%)', figures: ['40.8', '100', '59.2']"),
 ("figures: ['116', '69.3', '59.8', '79.2', '65.5', '99.3', '82.6', '99.4', '91.4', '97.9', '0.06', '1', '17', '99']", "figures: ['116', '69.3', '59.8', '79.2', '65.5', '99.3', '82.6', '99.4', '91.4', '97.9', '100', '0.06', '1', '17', '99']"),
])
patch('slides_a.js', [
 ("s = D.slide('light', { title: 'What changes for whom', refs: ['P27'],", "s = D.slide('light', { title: 'What changes for whom', refs: ['P27', 'S21', 'P29'],"),
 ("s = D.slide('light', { title: 'How success will be measured', refs: ['P29'],", "s = D.slide('light', { title: 'How success will be measured', refs: ['P29', 'A04'],"),
])
patch('slides_b.js', [
 ("eyebrow(s, `Feature inventory · ${k + 1} of 2`);", "eyebrow(s, k === 0 ? 'Feature inventory · live and partial' : 'Feature inventory · partial and planned');"),
 ("{ x: 64, y: 136, w: 530, h: 18", "{ x: 64, y: 136, w: 530, h: 18"),
])
patch('slides_c.js', [
 ("eyebrow(s, `Security zoning · allowed connections ${k + 1} of 2 · target`);", "eyebrow(s, k ? 'Security zoning · allowed connections, continued · target' : 'Security zoning · allowed connections · target');"),
 ("s = D.slide('light', { title: 'Zoning: deployed today vs target', refs: ['A07', 'A03', 'A13', 'A02'],", "s = D.slide('light', { title: 'Zoning: deployed today vs target', refs: ['A07', 'A03', 'A13', 'A02', 'A08'],"),
 ("eyebrow(s, 'Appendix · references 1 of 2');", "eyebrow(s, 'Appendix · references: data sources');"),
 ("eyebrow(s, 'Appendix · references 2 of 2');", "eyebrow(s, 'Appendix · references: repository');"),
])
patch('gen_manifest.py', [
 ("'Main source for the shipped stack", "'Main source for the shipped stack"),
 ("Shebar Janala: `docs/architecture/*` (30 Nov 2026)", "Shebar Janala: `docs/architecture/` (30 Nov 2026)"),
 ("(reviewed in `docs/architecture/01`)", "(reviewed in `docs/architecture/01-existing-architecture.md`)"),
 ("('Knowledge pipeline doc', '`KNOWLEDGE-PIPELINE.md`: fetcher not built'", "('Knowledge pipeline doc', '`[Misc]/docs/technical/KNOWLEDGE-PIPELINE.md`: fetcher not built'"),
])
print('ok')
