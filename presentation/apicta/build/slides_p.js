'use strict';
// Section P: hosting and security zoning on PayNext DC & DR (owner-confirmed, 1 Dec 2026)
const path = require('path');
const lib = require('./lib');
const { C, text, eyebrow, headline, footer, rect, line, image, imageData, grid, matrix, cards, mermaid, placeholder, ph, FONT_XB, REG } = lib;
const ALT = require('./alts');
const PN = path.join(lib.ASSETS, 'paynext');

function src(L, refs, extra) {
  const cites = [...new Set(refs.map((r) => L[r].cite))];
  let t = 'Sources: ' + cites.join('; ') + (extra ? '. ' + extra : '');
  if (t.length > 290) t = `Sources: ledger ${refs.join(', ')} (full citations in the appendix and manifest)` + (extra ? '. ' + extra : '');
  return t;
}
function arch(D, L, o) {
  const s = D.slide('light', { title: o.title, refs: o.refs, topics: o.topics || ['architecture', 'zoning'], criteria: o.criteria || ['Quality'], icon: o.icon, notes: o.notes });
  eyebrow(s, o.eb); headline(s, o.hl, { size: 28, h: 40 });
  mermaid(s, o.m, { y: 128, h: 358 });
  footer(s, src(L, o.refs, o.extra));
  return s;
}

module.exports = async function build(D, L, ic, ctx) {
  D.addSection('Hosting and security on PayNext');
  // ---------------------------------------------------------------- Hosted by PayNext
  let s = D.slide('dark', { title: 'Hosted by PayNext', refs: ['X01', 'X02', 'X03', 'X06'], topics: ['zoning', 'architecture'], criteria: ['Quality', 'Proof/Market'], icon: 'LuServer', notes: 'Owner statement (1 Dec 2026): Nagorik Shathi is being deployed on PayNext infrastructure; PayNext is PCI DSS compliant and has applied for a CCA licence. The PCI SSC logo is not used: the PCI SSC style guide says it may not be used to show compliance. Use the badge or certificate issued by PayNext\'s QSA instead.' });
  image(s, path.join(PN, 'paynext-logo-ivory.png'), { x: 64, y: 58, w: 118, h: 34, alt: 'PayNext logo', credit: { source: 'PayNext Brand Book (Sept 2026), logo variations page', license: 'PayNext brand asset, used with the owner\'s instruction', credit: 'PayNext' } });
  eyebrow(s, 'Where it runs', { y: 112 });
  headline(s, ['Our software, hosted on', { hl: ' PayNext\'s PCI DSS-compliant infrastructure' }], { y: 132, size: 32, h: 84, w: 760 });
  await cards(s, ic, [
    { icon: 'LuBadgeCheck', title: 'PCI DSS compliant', body: 'PayNext\'s DC and DR meet the payment card industry security standard.' },
    { icon: 'LuFileBadge', title: 'CCA licence applied', body: 'PayNext has applied to the Controller of Certifying Authorities.' },
    { icon: 'LuBuilding2', title: 'DC + DR', body: 'Two fully redundant sites with asynchronous replication.' },
    { icon: 'LuBrickWall', title: 'WAF + 2 firewall layers', body: 'Palo Alto perimeter, Cisco FTD server farm, web application firewall.' },
    { icon: 'LuLayers', title: 'DMZ and MZ', body: 'Public DMZ with no data; private MZ for workloads and data.' },
  ], { y: 232, h: 196, th: 42, bsize: 10.5 });
  rect(s, { x: 64, y: 444, w: 170, h: 40, line: C.brass, lw: 1.5, name: 'pci_badge' });
  text(s, [{ text: 'PCI DSS', options: { bold: true, fontSize: 14, color: C.brass, breakLine: true } }, { text: 'COMPLIANT HOSTING', options: { fontSize: 8, bold: true, color: C.ivory, charSpacing: 1.2 } }], { x: 74, y: 448, w: 156, h: 34, lh: 1.1, name: 'pci_badge_text' });
  placeholder(s, 'LOGO', 'PCI DSS badge or certificate issued by PayNext\'s QSA (the PCI SSC logo itself may not be used)', { x: 246, y: 444, w: 650, h: 40, size: 9.5 });

  // ---------------------------------------------------------------- Asset summary (A) + B
  let T = 'PayNext infrastructure assets';
  s = D.slide('light', { title: T, refs: ['X03'], topics: ['zoning', 'architecture'], criteria: ['Quality'], icon: 'LuServer', option: 'A' });
  eyebrow(s, 'PayNext infrastructure'); headline(s, 'Two fully redundant sites, enterprise hardware', { size: 30, h: 46 });
  grid(s, [
    ['Category', 'Assets', 'Qty', 'Purpose'],
    ['Core networking', '3 Cisco Catalyst 9300, 4 Nexus 93180YC-FX3/FX3H, 2 additional Nexus', '9', 'Low-latency data-centre switching'],
    ['Routing', '12 Cisco C8200-1N-4T routers', '12', 'Resilient DC and DR routing'],
    ['Security', '3 Cisco Secure Firewall 3105 NGFW, 3 Palo Alto PA-1410', '6', 'Perimeter and server-farm protection'],
    ['Compute', '6 Cisco UCS C240 M7SN, 2 UCS C240 M7SX', '8', 'Application and payment workloads'],
    ['High-speed links', '25 × 10G SFP, 4 × 40G copper, multiple 25G links', '47+', 'High-bandwidth interconnect'],
    ['Management', '3 Cisco C1300-24T-4X switches', '3', 'Monitoring and operations'],
    ['Physical', '8 backbone power cables, 40 Cat6 cables', '48+', 'Resilient physical layer'],
    [{ text: 'Architecture', bold: true }, 'Fully redundant DC and DR', { text: '2 sites', bold: true }, 'High availability, disaster recovery'],
  ], { y: 126, colW: [150, 382, 70, 230], size: 11, rowH: 38, boldFirst: true, totalRow: true, align: ['left', 'left', 'right', 'left'] });
  footer(s, src(L, ['X03']));
  await ALT.assets(D, L, ic, ctx, T, ['X03']);

  // ---------------------------------------------------------------- Mermaid architecture slides
  arch(D, L, { title: 'PayNext DC and DR network', refs: ['X02', 'X01'], icon: 'LuNetwork', eb: 'PayNext network · DC and DR', hl: 'Both sites are redundant at every layer', m: 'pn_network', extra: 'DR receives asynchronous replication from the DC over a secure tunnel', notes: 'Redrawn in Mermaid from PayNext\'s DC & DR network diagram (assets/paynext/network-dc-dr.png).' });
  arch(D, L, { title: 'Security zoning: DMZ and MZ', refs: ['X02', 'X07', 'A07'], icon: 'LuLayers', eb: 'Security zoning · where each part of Nagorik Shathi sits', hl: 'Public traffic stops in the DMZ; data lives in the MZ', m: 'pn_zones', notes: 'PayNext provides the DMZ and MZ zones. Placement of Nagorik Shathi components follows docs/architecture/02-03 mapped onto PayNext (deployment plan).' });
  arch(D, L, { title: 'One request through the zones', refs: ['X07', 'P09', 'P10'], icon: 'LuArrowRightLeft', eb: 'Request path · citizen to answer', hl: 'How one question travels through the zones', m: 'pn_sequence' });
  arch(D, L, { title: 'Kubernetes platform', refs: ['X04', 'X07'], icon: 'LuBoxes', eb: 'Application platform · PayNext Kubernetes', hl: 'Five workloads on a managed platform', m: 'pn_k8s', notes: 'Platform components from PayNext\'s deployment architecture: Kubernetes (3 masters, 4 workers), API gateway, MySQL, Vault (3 nodes), Redis, MongoDB (3), Kafka and Kafka Connect (3 + 3), Ceph, Elastic APM, Grafana, Prometheus, Loki, Alloy.' });
  arch(D, L, { title: 'Release pipeline', refs: ['X04', 'P02', 'E03'], icon: 'LuGitBranch', eb: 'CI/CD on PayNext', hl: 'Releases ship only after every check passes', m: 'pn_cicd' });
  arch(D, L, { title: 'Database across DC and DR', refs: ['X05'], icon: 'LuDatabase', eb: 'Data tier · MySQL InnoDB Cluster', hl: 'Three copies per site, replicated across sites', m: 'pn_mysql' });

  // ---------------------------------------------------------------- Zones table (A) + B
  T = 'What sits in each zone';
  s = D.slide('light', { title: T, refs: ['X02', 'X07'], topics: ['zoning'], criteria: ['Quality'], icon: 'LuLayers', option: 'A' });
  eyebrow(s, 'Security zoning on PayNext'); headline(s, 'Each zone, what it holds and who may reach it', { size: 30, h: 46 });
  grid(s, [
    ['Zone', 'Contains', 'Inbound', 'Outbound'],
    ['Edge', 'Cloudflare; Palo Alto PA-1410 perimeter firewalls', 'Internet, HTTPS only', 'DMZ only'],
    ['DMZ', 'Web application firewall, API gateway, jump server. No data', 'From the perimeter firewall', 'MZ through the Cisco FTD firewall'],
    ['MZ · workloads', 'Citizen, admin, worker, AI gateway and scraper runtimes (Kubernetes)', 'API gateway; staff via jump server', 'Data services; approved hosts via egress proxies'],
    ['MZ · data', 'MySQL InnoDB, Redis, Vault, Kafka, Ceph', 'Listed runtimes only', 'DR replication over a secure tunnel'],
    ['MZ · utility', 'Grafana, Prometheus, Loki, Elastic APM, jump host', 'Staff over VPN', 'Read-only monitoring'],
  ], { y: 130, colW: [140, 300, 196, 196], size: 11, rowH: 54, boldFirst: true });
  footer(s, src(L, ['X02', 'X07']));
  await ALT.zones(D, L, ic, ctx, T, ['X02', 'X07']);

  // ---------------------------------------------------------------- Flows table (A) + B
  T = 'Allowed connections';
  s = D.slide('light', { title: T, refs: ['A07', 'X07'], topics: ['zoning'], criteria: ['Quality'], icon: 'LuArrowRightLeft', option: 'A' });
  eyebrow(s, 'Allowed connections · deny everything else'); headline(s, 'Who may talk to whom, and how', { size: 30, h: 46 });
  grid(s, [
    ['Flow', 'From', 'To', 'Protocol', 'Rule'],
    ['Entry', 'Citizen device', 'Cloudflare and perimeter firewall', 'HTTPS 443', 'TLS 1.2+; HTTP redirected'],
    ['F1, F2', 'Perimeter', 'WAF, API gateway, citizen runtime', 'HTTPS 443 / 8443', 'Citizen routes only'],
    ['F3', 'Staff (VPN, jump server)', 'Admin runtime', 'HTTPS 8443', 'Staff sign-in and MFA'],
    ['F4, F5', 'Citizen runtime, worker', 'AI gateway', 'REST / mTLS 8443', 'Limited message or fixed plan'],
    ['F6', 'Scraper', 'Worker ingestion API', 'REST / mTLS 8443', 'Scraper starts every connection'],
    ['F7', 'Citizen, admin, worker', 'MySQL InnoDB', 'TLS 5432', 'A separate database role per runtime'],
    ['F10 to F12', 'AI gateway, scraper, runtimes', 'Approved external hosts', 'HTTPS 443', 'Egress proxies; allow-list only'],
  ], { y: 126, colW: [80, 190, 214, 130, 218], size: 10.5, rowH: 38, boldFirst: true });
  text(s, 'Blocked and tested: internet to the MZ · DMZ to the database · scraper to the database or AI gateway · citizen runtime to drafts or raw evidence.', { x: 64, y: 444, w: 832, h: 32, size: 11, bold: true, color: C.deepBrass });
  footer(s, src(L, ['A07', 'X07'], 'Port numbers are from the zoning design and may change'));
  await ALT.flows(D, L, ic, ctx, T, ['A07', 'X07']);

  // ---------------------------------------------------------------- Earlier hosting vs PayNext (A) + B
  T = 'From earlier hosting to PayNext';
  s = D.slide('light', { title: T, refs: ['A03', 'X02', 'X04', 'X05', 'A08'], topics: ['zoning', 'architecture'], criteria: ['Quality'], icon: 'LuMoveRight', option: 'A' });
  eyebrow(s, 'Hosting move'); headline(s, 'From a single cloud runtime to PayNext DC and DR', { size: 30, h: 46 });
  matrix(s, [
    ['', 'Earlier hosting', 'On PayNext', 'Phase'],
    ['PUBLIC ENTRY', 'Vercel edge', 'Cloudflare, Palo Alto perimeter, WAF', '2'],
    ['APPLICATION', 'One runtime for pages, API, admin, AI and scraper', 'Separate Kubernetes runtimes in the MZ', '2'],
    ['DATA', 'Turso/libSQL, one credential', 'MySQL InnoDB at DC and DR, a role per runtime', '3'],
    ['SECRETS', 'Environment files', 'Vault, 3 nodes', '3'],
    ['MONITORING', 'Console logs', 'Grafana, Prometheus, Loki, Elastic APM', '2'],
    ['SCRAPER AND AI', 'Inside the web runtime', 'Isolated jobs and AI gateway with egress allow-lists', '4 and 5'],
  ], { y: 128, colW: [140, 280, 330, 82], rowH: [28, 44, 44, 44, 40, 40, 44], size: 11, align: ['left', 'left', 'left', 'center'] });
  footer(s, src(L, ['A03', 'X02', 'X04', 'X05', 'A08']));
  await ALT.hosting(D, L, ic, ctx, T, ['A03', 'X02', 'X04', 'X05', 'A08']);

  // ---------------------------------------------------------------- Security controls (A) + B
  T = 'Security controls';
  s = D.slide('light', { title: T, refs: ['X01', 'X02', 'X04', 'P17', 'P11', 'P13', 'A09'], topics: ['zoning'], criteria: ['Quality'], icon: 'LuShieldCheck', option: 'A' });
  eyebrow(s, 'Security controls'); headline(s, 'Controls at every layer', { size: 30, h: 46 });
  grid(s, [
    ['Layer', 'Control'],
    ['Hosting', 'PayNext DC and DR: PCI DSS compliant; CCA licence applied'],
    ['Network', 'Cloudflare, Palo Alto perimeter firewalls, WAF, Cisco FTD server-farm firewalls, DMZ and MZ'],
    ['Access', 'Staff through VPN and jump server; scrypt-hashed PINs, lockout, rotating refresh tokens'],
    ['Secrets', 'Vault (3 nodes) instead of environment files'],
    ['Data', 'Redaction before AI calls; health data and AI-log values encrypted (AES-256-GCM)'],
    ['Audit', 'Hash-chained ledger and staff audit log; offline audit script'],
    ['Delivery', 'SonarQube quality gate, automated tests and Argo CD releases'],
  ], { y: 126, colW: [150, 682], size: 11, rowH: 40, boldFirst: true });
  text(s, 'An internal architecture review (30 Nov 2026) set out 30 findings and a phased fix plan; it is shared with judges on request.', { x: 64, y: 456, w: 832, h: 28, size: 10.5, color: C.smoke, italic: true });
  footer(s, src(L, ['X01', 'X02', 'X04', 'P17', 'P11', 'P13', 'A09']));
  await ALT.controls(D, L, ic, ctx, T, ['X01', 'X02', 'X04', 'P17', 'P11', 'P13', 'A09']);

  // ---------------------------------------------------------------- Migration (mermaid timeline)
  arch(D, L, { title: 'Migration plan', refs: ['A08', 'X07'], icon: 'LuMilestone', eb: 'Migration to PayNext · each phase ends with a check', hl: 'Fix the rules first, then move the infrastructure', m: 'pn_migration', topics: ['zoning', 'architecture'] });

  // ---------------------------------------------------------------- Privacy (A) + B
  T = 'Protecting citizen data by type';
  s = D.slide('light', { title: T, refs: ['A15', 'P12'], topics: ['zoning'], criteria: ['Quality'], icon: 'LuEyeOff', option: 'A' });
  eyebrow(s, 'Privacy by data type'); headline(s, 'Each kind of personal data has its own rule', { size: 30, h: 46 });
  grid(s, [
    ['Data', 'Main protection'],
    ['Accounts and sessions', 'Limit staff access; revoke sessions; record when staff reveal a phone number'],
    ['Profile facts (income, disability, pregnancy)', 'Collect only what a rule needs; encrypt the most sensitive fields'],
    ['Chat messages', 'Retention periods; identifiers removed before provider calls; kept out of standard logs'],
    ['Eligibility history', 'Save only the facts the rule used; encrypt sensitive values'],
    ['Speech', 'Consent first; not stored by default; approved providers only'],
    ['Phone cache', 'Expiry; cleared at sign-out; excluded from Android backups'],
  ], { y: 130, colW: [270, 562], size: 11, rowH: 42, boldFirst: true });
  text(s, 'Logs are cleaned before they leave the application: no tokens, PINs, ID numbers, message text or raw prompts.', { x: 64, y: 446, w: 832, h: 20, size: 11.5, bold: true });
  footer(s, src(L, ['A15']));
  await ALT.privacy(D, L, ic, ctx, T, ['A15', 'P12']);
};
