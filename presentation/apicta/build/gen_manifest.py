"""Generate ASSET-AND-PLACEHOLDER-MANIFEST.md next to the deck from build_meta.json and ledger.json."""
import json, os, subprocess, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(OUT_DIR, '..', '..'))
meta = json.load(open(os.path.join(HERE, 'build_meta.json'), encoding='utf8'))
L = json.load(open(os.path.join(HERE, 'ledger.json'), encoding='utf8'))

slides_for = {}
for n, refs in meta['slideRefs'].items():
    for r in refs: slides_for.setdefault(r, []).append(int(n))
esc = lambda t: str(t).replace('|', '\\|').replace('\n', ' ')
out = []
w = out.append
w('# Asset and placeholder manifest: Nagorik Shathi APICTA 2026 deck\n')
w(f"Deck: `{meta['out']}` · {meta['slideCount']} slides · generated {meta['built'][:19].replace('T', ' ')} UTC by `build/gen_manifest.py` from the same data the deck was built from.\n")
opts = meta.get('options', {})
pairs = {}
for k, v in opts.items(): pairs.setdefault(v['pair'], {})[v['option']] = int(k)
w('## 0. Choose A or B\n')
w('These slides exist twice: Option A keeps the table, Option B shows the same content as icon cards, a photo layout or a Mermaid infographic. Each pair shares the same title, sources and placeholders. Delete one of each pair; the deck then has ' + str(meta['slideCount'] - len(pairs)) + ' slides.\n')
w('| Topic | Option A (table) | Option B (visual) |\n|---|---:|---:|')
for t, ab in sorted(pairs.items(), key=lambda x: x[1].get('A', 0)):
    w(f"| {esc(t)} | {ab.get('A', '—')} | {ab.get('B', '—')} |")
w('')
w('Contents: 0. Choose A or B · 1. Placeholders · 2. Images and logos · 3. Claim ledger · 4. Discrepancy log · 5. APICTA criteria coverage · 6. Required topics coverage · 7. Document inventory · 8. Design-system adaptations · 9. Handling of internal security material\n')

# 1 placeholders
w('## 1. Placeholders\n')
w('Every placeholder in the deck, in slide order. The label is the exact text on the slide.\n')
w('| # | Slide | Type | What is needed | Exact label |\n|---|---:|---|---|---|')
for i, p in enumerate(sorted(meta['placeholders'], key=lambda p: (p['slide'], p['label'])), 1):
    w(f"| {i} | {p['slide']} | {p['type']} | {esc(p['desc'])} | `{esc(p['label'])}` |")
counts = {}
for p in meta['placeholders']: counts[p['type']] = counts.get(p['type'], 0) + 1
w('\nCounts by type: ' + ', '.join(f'{k} {v}' for k, v in sorted(counts.items())) + f" · total {len(meta['placeholders'])}\n")

# 2 images
w('## 2. Images and logos\n')
w('| Slide | File or asset | Source | Licence | Credit |\n|---:|---|---|---|---|')
for im in sorted(meta['images'], key=lambda i: (i['slide'], i['file'])):
    w(f"| {im['slide']} | `{esc(im['file'])}` | {esc(im.get('source', ''))} | {esc(im.get('license', ''))} | {esc(im.get('credit', ''))} |")
w('\nNotes: Wikimedia Commons photos were downloaded through the Commons API with their licence metadata (`assets/photos/credits.json`). CC BY-SA 4.0 requires attribution and share-alike for adaptations; the photos are used uncropped except for frame fitting, and credited on the slide and here. Technology logos come from the Simple Icons collection (CC0 for the collection); each mark is a trademark of its owner and is used only to name the technology, with no partnership implied. No government or institution logo is used. The APICTA logo appears only inside the team\'s own 2025 certificate image.\n')

# 3 ledger
w('## 3. Claim ledger\n')
w('Status values: verified-code (read in source), verified-run (reproduced locally), official (government or official publication), press (official figure as reported by the press; primary not read), docs-only (project document; not independently checked), reported (internal status note; not checked), derived (calculated here; formula in the claim), conflict, unverified, placeholder.\n')
w('| ID | Claim | Source | Status | Slides |\n|---|---|---|---|---|')
for k in sorted(L):
    e = L[k]
    paths = (' Paths: ' + ', '.join(f'`{p}`' for p in e.get('paths', []))) if e.get('paths') else ''
    w(f"| {k} | {esc(e['claim'])} | {esc(e['source'])}{paths} | {e['status']} | {', '.join(map(str, sorted(set(slides_for.get(k, []))))) or '—'} |")

# 4 discrepancy log
w('\n## 4. Discrepancy log\n')
w('| # | Topic | Side A | Side B | How the deck handled it | Still open |\n|---|---|---|---|---|---|')
disc = [
 ('Product name', 'Nagorik Sathi: repo, `Logo_Nagorik_Sathi.png`, `Nagorik-Sathi-Competition-Sections.docx`, latest commit', 'Nagorik Shathi: Play listing English name and `nagorik-shathi-app.vercel.app`; Shebar Janala: `docs/architecture/` (30 Nov 2026), APICTA 2025, BCOLBD', 'Uses "Nagorik Shathi (নাগরিক সাথী)" throughout; earlier names only in provenance (slides 2, 76, 77, 89). One constant in `build/slides_*.js`', 'Owner to confirm the English spelling'),
 ('Two brand marks', 'Repo logo: hands, people, chat bubble (teal/coral)', 'Play Store icon: doorway and path (navy/green)', 'Deck uses the Play Store icon, the shipped app identity', 'Owner to confirm which mark is current'),
 ('Which codebase', 'This repo (`feat/jev-semantic-evidence`, working tree on c32b1bb): 47 tables, 60 route files, 86 handlers, 19 modules; no scraper; no Google/email sign-in', 'Shipped backend BE 649548e and Flutter APP 71a7feb (reviewed in `docs/architecture/01-existing-architecture.md`): 50 tables, 71 route files, 102 handlers, 20 modules, discovery scraper, Google/Firebase sign-in. Not on this machine', 'Both shown side by side (slide 44); features labelled by evidence; architecture slides follow the review of the shipped stack; AI and evaluation slides follow this repo', 'Give judges the shipped repos or tag what was evaluated'),
 ('Hosting', 'Cloudflare Workers (`wrangler.jsonc`, earlier docs), then Vercel + Turso (deployment guide, review of 30 Nov 2026)', 'PayNext DC and DR: owner statement of 1 Dec 2026, treated as source of truth', 'PayNext shown as the hosting; Cloudflare and Vercel as history (hosting-move slide)', 'Deployment to PayNext in progress; confirm go-live'),
 ('Database', 'Architecture review (docs/architecture/02): PostgreSQL target', 'PayNext platform: MySQL InnoDB Cluster (owner-supplied diagram)', 'MySQL InnoDB on PayNext; libSQL to MySQL move listed as migration phase 3', 'Confirm the database choice with the platform team'),
 ('PCI DSS logo', 'Owner: show the PCI DSS logo', 'PCI SSC Public Brand Style Guide: the PCI SSC logo may not be used by external organisations without permission, and no "PCI DSS compliant" logo exists', 'Typographic "PCI DSS · compliant hosting" badge plus a LOGO placeholder for the badge or certificate issued by PayNext\'s QSA', 'Supply the QSA-issued badge or the Attestation of Compliance'),
 ('Region', '`vercel.json`: pdx1 (US)', 'Deployment guide: Singapore', 'Moot after the move to PayNext; not shown', 'AI provider data location still needs review'),
 ('Play Store status', 'User: app is on the Play Store', 'Repo: `docs/play-store/listing.md` is a draft "copy into Play Console"; review says release status unknown', 'Store facts left as placeholders (slide 73)', 'Owner to supply link, package, installs, rating'),
 ('Complaint pilot', 'Preliminary whitepaper §2.3 and `Nagorik-Sathi-Competition-Sections.docx`: 2 districts, 33 citizens, 102 complaints', 'Final whitepaper: no pilot or field outcome completed; no records in either repo', 'Not used as evidence; shown as a conflict (slides 23, 77, 89)', 'Produce records or withdraw the claim'),
 ('Awards count', '`docs/Final_Shebar_janala.pptx` slide 6: "7 awards"', '3 images in that deck', 'Only the 3 evidenced shown; placeholder for the rest (slide 76)', 'Certificates for the other 4'),
 ('Innovation World Cup result', 'Deck caption: Runner-Up', 'Photo: "Category: SDG", "Bronze Medal"; product name not visible', 'Shown as CONFLICT (slide 76)', 'Owner to confirm result and product'),
 ('APICTA 2025 result', 'Deck slide 6 groups it under "awards"', 'Certificate: Certificate of Participation as a nominee', 'Called "nominee" (slides 2, 76, 77)', '—'),
 ('Live programme count', 'This repo seed: 42 programmes', 'Internal status note and Play screenshot: 59 services', '59 shown as reported; 42 as repo seed (slide 31)', 'Verify on the live database'),
 ('Users', 'Internal note: 13 users (30 Nov 2026)', 'No analytics export in the repo', 'Shown as "reported" (slides 4, 74, 82)', 'Confirm whether test accounts are included'),
 ('Competition write-up vs evidence', '`Nagorik-Sathi-Competition-Sections.docx`: "covering 42 programmes across all 64 districts", "runs on Cloudflare", "people without smartphones can check their status by dialling a USSD code"', 'USSD has no aggregator; hosting moved to Vercel; programmes are unverified', 'Deck states USSD as not connected and hosting as Vercel', 'Update the write-up before reuse'),
 ('README keyless claim', 'README: with no key, eligibility decisions are identical', 'Onboarding run: keyless mode holds every fact for confirmation', 'Fallback slide states facts are held (slide 52)', 'Fix README'),
 ('Literacy rate', 'Final census report (via Financial Express): 74.80%', 'Preliminary report: 74.66%', 'Final figure used; preliminary noted (slide 8)', 'Read the BBS final volume'),
 ('Social security budget FY2025-26', 'Finance Division report: Tk 1,16,731 crore (14.78% of budget)', 'Press: Tk 95,908 crore or Tk 1.17 trillion under other definitions', 'Official Finance Division figure used (slide 10)', '—'),
 ('Old Age Allowance amount', 'Finance Division FY2025-26: Tk 650', 'Repo seed (FY2026-27 news): Tk 700, pending review', 'Official FY2025-26 on slide 11; seed desk check on slide 37, each labelled by year', 'Verify against the FY2026-27 circular'),
 ('Chat time limits', 'Host 30 s', 'Pipeline 32 s; request 45 s', 'Shown as a known gap (slide 52)', 'Fix planned'),
 ('AI-SYSTEM-SPEC.md', 'Does not mention Jev', 'Code and evaluation use Jev first', 'Deck follows code', 'Update the spec'),
 ('Knowledge pipeline doc', '`[Misc]/docs/technical/KNOWLEDGE-PIPELINE.md`: fetcher not built', 'Review of BE 649548e: fetcher and candidate review exist', 'Deck follows the review (slide 38) labelled docs-only', '—'),
 ('Social-protection exclusion figure', '53.9% excluded (press report of an HIES 2022 analysis)', 'Primary analysis not read; fetch failed', 'Labelled PRESS REPORT, primary not read (slides 4, 12)', 'Cite the taskforce report directly'),
]
for i, d in enumerate(disc, 1): w(f"| {i} | " + ' | '.join(esc(x) for x in d) + ' |')

# 5 criteria
w('\n## 5. APICTA criteria coverage\n')
w('Criteria from apicta.org (fetched 1 Dec 2026). The entry category is a placeholder: HC-PSG (Public Sector & Government) or HC-IC (Inclusion & Community Services). The 30% criterion differs: PSG "Proof of Concept" (accessibility and reach; transparency and impact on quality of life), IC "Market Potential" (market share and potential; business and financial model). PSG eligibility text: "Only nominations from Government owned or controlled entities or Government led delivered can apply."\n')
names = {'Uniqueness': 'Uniqueness (25%)', 'Proof/Market': 'Proof of Concept (PSG) / Market Potential (IC) (30%)', 'Features': 'Functionalities and Features (25%)', 'Quality': 'Quality / Quality and Application of Technology (20%)'}
w('| Criterion | Slides |\n|---|---|')
for k, v in names.items(): w(f"| {v} | {', '.join(map(str, sorted(set(meta['criteria'].get(k, [])))))} |")

# 6 topics
w('\n## 6. Required topics coverage\n')
tnames = {'problem': 'Problem statement', 'social': 'Social reality in Bangladesh, with statistics', 'solution': 'Solution and how it changes things', 'features': 'Features, all of them, with status', 'architecture': 'Architecture, data flow, AI and decision components', 'zoning': 'Security zoning: MZ and DMZ', 'playstore': 'Play Store app', 'traction': 'Traction, including the low revenue', 'tamsamsom': 'TAM, SAM and SOM', 'business': 'Business model and revenue model', 'statistics': 'Statistics throughout'}
w('| Topic | Slides |\n|---|---|')
for k, v in tnames.items(): w(f"| {v} | {', '.join(map(str, sorted(set(meta['topics'].get(k, [])))))} |")

# 7 document inventory
w('\n## 7. Document inventory (Phase 1)\n')
w('Documents found and how they were used. "History" means present in git history but deleted from the working tree; the same files exist in the untracked `[Misc]/docs/` copy. Nothing was restored, moved or deleted.\n')
inv = [
 ('docs/architecture/README.md and 01-08 (+ diagrams)', 'Architecture review of APP 71a7feb / BE 649548e', '30 Nov 2026', 'Main source for the shipped stack, zoning (03), AI (04), data pipeline (05), deployment (07), gap analysis (08). Marked INTERNAL: summarised at architecture level only'),
 ('docs/play-store/listing.md, release-notes.txt, screenshots/, icon, feature graphic', 'Play Console draft and assets', '30 Nov 2026', 'Store listing facts, screenshots (v1.0.3, sample data), app icon'),
 ('docs/Final_Shebar_janala.pptx', 'Team BCOLBD/final deck (27 slides, mostly images)', 'modified 1 Dec 2026', 'Award photos and certificate (slide 6); "7 awards" claim checked'),
 ('docs/Nagorik-Sathi-Pitch-Deck.pptx', 'Pitch deck, 46 slides', '22 Aug 2026', 'Business model (slide 40), civic layer narrative, anomaly rules'),
 ('Nagorik-Sathi-Competition-Sections.docx (repo root)', 'Six-dimension competition write-up', '1 Nov 2026', 'Intended value, version history; contains the unbacked pilot claim (logged)'),
 ('ONBOARDING-REPORT.md (repo root)', 'Verified onboarding report', '1 Nov 2026', 'Verified-run results (tests, evals, ledger audit), feature status, defects'),
 ('[Misc]/docs/Shebar_Janala_BCOLBD_2026_Final_Whitepaper.md', 'Final BCOLBD whitepaper', 'Sep 2026', 'Problem chain §01, channels §02, theory of change §22, business note'),
 ('[Misc]/docs/research-and-submissions/ShebarJanala_whitepaper.pdf', 'Preliminary whitepaper', 'Aug 2026', 'Source of the unbacked pilot claim'),
 ('[Misc]/docs/technical/Shebar-Janala-BCOLBD-2026-Technical-Documentation-v3.1 ... v3.5.docx (and v3, v3.3, v3.5 copies in [Misc]/docs/)', 'Technical documentation versions', 'Sep 2026', 'Superseded for architecture by docs/architecture (30 Nov). v3.5 is the latest version; not re-read in full for this deck (see note below)'),
 ('[Misc]/docs/product/AccessAI.pdf, AccessAI-PRD-Review.md, PRODUCT-HANDOFF.md, OPEN-QUESTIONS.md', 'PRD v3.0 and review; handoff; open questions', 'Jul-Sep 2026', 'Problem framing, open questions (appeal path, verification owner)'),
 ('[Misc]/docs/competition/*.md', 'Pitch spine, Q&A playbook, demo runbook, submission compliance (BCOLBD)', 'Sep 2026', 'Background only'),
 ('[Misc]/docs/technical/*.md (ARCHITECTURE, AI-SYSTEM-SPEC, DEVIATIONS, KNOWLEDGE-PIPELINE, LEDGER-INTEGRITY, COMPLIANCE, TESTING, API, EXTERNAL)', 'Technical notes', 'Jul-Sep 2026', 'Ledger scoping; discrepancies logged'),
 ('evaluation/results/*.md, evaluation/jev/README.md, evaluation/audit/*.md', 'Evaluation outputs and audits', '30 Sep 2026', 'All AI and evaluation figures'),
 ('src/lib/db/seed/VERIFICATION.md', 'Programme amount desk check', '30 Sep 2026', 'Verification example'),
]
w('| Path | What it is | Date | Used for |\n|---|---|---|---|')
for r in inv: w('| ' + ' | '.join(esc(x) for x in r) + ' |')
w('\nNote on versions: the technical documentation exists as v3, v3.1, v3.2, v3.3, v3.4 and v3.5 (docx/pdf). The architecture description in this deck relies on the newer 30 Nov 2026 architecture review rather than v3.5, because v3.5 describes the September Cloudflare deployment of this repository and predates the Flutter app and scraper. Earlier versions were not diffed for dropped content in this pass.\n')
try:
    hist = subprocess.run(['git', '-C', REPO, 'ls-tree', '-r', '--name-only', 'HEAD', 'docs'], capture_output=True, text=True).stdout.split()
    w(f'Files under `docs/` in git HEAD (deleted from the working tree, copies in `[Misc]/docs/`): {len(hist)}.\n')
except Exception as e:
    w(f'git listing failed: {e}\n')

# 8 design-system adaptations
w('## 8. Design-system adaptations\n')
w('Changes made on 1 Dec 2026 at the owner\'s request: evidence labels (VERIFIED, PRESS REPORT and so on) and the slide explaining them were removed; sources stay in every footer and in the ledger. Architecture slides are now Mermaid diagrams (sources in `build/mermaid/*.mmd`, renders in `assets/mermaid/`). Every slide carries an icon badge; table slides have a visual Option B. More Bangladesh photos were added. PayNext hosting, DMZ/MZ zoning, Kubernetes, CI/CD and the MySQL cluster come from the owner\'s statement and four PayNext infrastructure images (`assets/paynext/`).\n')
w('The deck follows "Presentation Design System: Graphite & Brass" (tokens, Montserrat, 960 x 540 artboard, 64 pt margins, archetypes A1-A11). The design system was written for a Paynext deck; Paynext branding is not used. Adaptations, each deliberate:\n')
for a in [
 'Bangla script: Montserrat has no Bengali glyphs, so Bangla runs use Nirmala UI (ships with Windows). This is a second font family, which the design system otherwise forbids.',
 'Photography: the design system says the source used no stock photos. The brief asked for real Bangladeshi context photos, so two slides use one photo each inside a designated split region (A2 right half), credited on the slide.',
 'Screenshots: feature slides extend A4 with real product screenshots in the right region, as the design system allows for "a brand-relevant functional screenshot within an existing designated content region".',
 'Diagrams: architecture, zoning and flow slides use flat, square, editable shapes in palette colours. The design system has no diagram archetype; these follow its geometry rules (no shadows, no rounded cards).',
 'Evidence tags and placeholder boxes are new small components, needed for the honesty rules of the brief.',
 'Some headlines are 30-34 pt rather than 36-38 pt where a slide carries a dense table or diagram; appendix reference tables use 7.5-9 pt text.',
 'Icons appear on every slide (top-right badge) and in card layouts, at the owner\'s request; the design system limits icons to product sheets.',
 'Mermaid diagrams use the palette through classDef styles and include brand-coloured technology icons (Iconify logos pack); headlines on diagram slides are 28 pt so the diagram gets the space.',
 'Option B slides use flat, square icon cards; the design system prefers flush fields over cards.',
 'The PayNext logo (official brand book) appears on the hosting slide, at the owner\'s instruction. The PCI SSC logo is not used: its brand guide forbids use by external organisations and says no PCI DSS compliance logo exists.',
]: w(f'- {a}')

# 9 security material
w('\n## 9. Handling of internal security material\n')
w('`docs/architecture/README.md`, `01` and `08` are marked internal: they list open weaknesses and say the code repositories are public. The deck therefore shows the target zoning (Z0-Z5, flows F1-F12) and an architecture-level "today vs target" comparison, and says an internal review with 30 findings exists. It does not reproduce individual findings, file paths of weaknesses, or exploit-relevant detail. Decide before submission whether even the "today" column (one runtime, one database credential, Vercel edge only) is acceptable to share.\n')

open(os.path.join(OUT_DIR, 'ASSET-AND-PLACEHOLDER-MANIFEST.md'), 'w', encoding='utf8').write('\n'.join(out) + '\n')
print('manifest written:', len(out), 'lines')
