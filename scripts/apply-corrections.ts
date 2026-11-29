/* eslint-disable no-console */
import './load-env';
import { and, eq, isNotNull, like, or } from 'drizzle-orm';
import { db, initialisePragmas, sqlClient } from '../src/lib/db/client';
import * as s from '../src/lib/db/schema';
import { SEED_OPPORTUNITIES } from '../src/lib/db/seed';
import { programmeDocument } from '../src/lib/db/seed/insert-programme';

/**
 * Brings corrected programmes in an EXISTING database in line with the seed
 * definitions, replaces the old legal aid helpline, and removes the sample
 * deadlines. Nothing else is touched, and it can be run again.
 *
 *   npm run db:corrections              show what would change
 *   npm run db:corrections -- --apply   change it
 */
const apply = process.argv.includes('--apply');

const CORRECTED = [
  'old-age-allowance', 'widow-allowance', 'disabled-student-stipend', 'hijra-livelihood-support',
  'cancer-kidney-liver-assistance', 'government-legal-aid', 'vgd-programme',
];

/** Seeded programmes only: a deadline on anything else was set by a person. */
const SAMPLE_DEADLINES = [
  'agricultural-input-assistance', 'bangabandhu-overseas-fellowship', 'disabled-student-stipend',
  'food-friendly-programme', 'jms-women-skills-training', 'nsda-free-skills-training',
  'nst-research-fellowship', 'pm-education-assistance-stipend', 'secondary-education-stipend',
  'smef-credit-wholesale', 'ugc-research-grant', 'vgd-programme', 'youth-development-training-loan',
];

const OLD_LINE = /16430|১৬৪৩০/;
const newLine = (text: string) =>
  text
    .replace('Helpline 16430 is open 24 hours.', 'Helpline: 16699.')
    .replace(/(হেল্পলাইন)\s*১৬৪৩০[^।]*(চব্বিশ|২৪)[^।]*।/, '$1: ১৬৬৯৯।')
    .replace(/১৬৪৩০\s*(হেল্পলাইন)[^।]*(চব্বিশ|২৪)[^।]*।/, '$1: ১৬৬৯৯।')
    .replaceAll('16430', '16699')
    .replaceAll('১৬৪৩০', '১৬৬৯৯');

const short = (value: unknown) => {
  const text = value === null || value === undefined ? '(none)' : typeof value === 'string' ? value : JSON.stringify(value);
  return text.length > 110 ? `${text.slice(0, 107)}...` : text;
};

/** Income conditions and required fields, in words, so a rule change is readable. */
function describeRules(rules: unknown): string {
  const out: string[] = [];
  const walk = (node: { kind: string; field?: string; operator?: string; value?: unknown; children?: unknown[] }) => {
    if (node.kind === 'condition') {
      if (node.field === 'monthlyIncome') out.push(`monthly income ${node.operator} ${String(node.value)}`);
    } else (node.children ?? []).forEach((c) => walk(c as typeof node));
  };
  const set = rules as { root: Parameters<typeof walk>[0] };
  walk(set.root);
  return out.join(', ') || 'no income condition';
}

/** Condition ids differ between runs, so they are ignored when comparing. */
const sameRules = (a: unknown, b: unknown) => {
  const strip = (v: unknown) => JSON.stringify(v, (k, x) => (k === 'id' ? undefined : x));
  return strip(a) === strip(b);
};

async function main() {
  await initialisePragmas();
  let changes = 0;

  for (const slug of CORRECTED) {
    const o = SEED_OPPORTUNITIES.find((x) => x.slug === slug)!;
    const [row] = await db.select().from(s.opportunities).where(eq(s.opportunities.slug, slug)).limit(1);
    if (!row) {
      console.log(`\n${slug}: not in this database, skipped`);
      continue;
    }
    if (row.verifiedBy) {
      console.log(`\n${slug}: verified by a person, left alone`);
      continue;
    }
    const next = {
      title: o.title[0],
      titleBn: o.title[1],
      summary: o.summary[0],
      summaryBn: o.summary[1],
      description: o.description[0],
      descriptionBn: o.description[1],
      benefits: o.benefits[0],
      benefitsBn: o.benefits[1],
      benefitAmount: o.benefitAmount ?? null,
      applicationProcess: o.steps.map((step, i) => ({ step: i + 1, en: step[0], bn: step[1] })),
      applyUrl: o.applyUrl ?? null,
      officialUrl: o.sourceUrl ?? null,
      sourceUrl: o.sourceUrl ?? null,
      sourceNote: o.sourceNote?.[0] ?? null,
      verificationStatus: o.sourceCheck?.status ?? row.verificationStatus,
    };
    const different = (Object.keys(next) as (keyof typeof next)[]).filter(
      (key) => JSON.stringify(next[key]) !== JSON.stringify(row[key]),
    );
    const [active] = await db
      .select()
      .from(s.eligibilityRules)
      .where(and(eq(s.eligibilityRules.opportunityId, row.id), eq(s.eligibilityRules.active, true)))
      .limit(1);
    const rulesChanged = Boolean(o.rules && (!active || !sameRules(active.ruleJson, o.rules)));
    if (different.length === 0 && !rulesChanged) continue;

    changes += 1;
    console.log(`\n${slug}`);
    for (const key of different) {
      // Bangla twins follow their English field; listed once.
      if (key.endsWith('Bn') || key === 'officialUrl') continue;
      console.log(`  ${key}:\n    was: ${short(row[key])}\n    new: ${short(next[key])}`);
    }
    if (rulesChanged) {
      console.log(`  eligibility:\n    was: ${active ? describeRules(active.ruleJson) : '(none)'}\n    new: ${describeRules(o.rules)}`);
    }
    if (!apply) continue;

    await db
      .update(s.opportunities)
      .set({ ...next, version: row.version + 1, updatedAt: new Date() })
      .where(eq(s.opportunities.id, row.id));
    if (rulesChanged) {
      await db.update(s.eligibilityRules).set({ active: false }).where(eq(s.eligibilityRules.opportunityId, row.id));
      await db.insert(s.eligibilityRules).values({
        opportunityId: row.id,
        ruleJson: o.rules!,
        priority: 0,
        version: (active?.version ?? 0) + 1,
        active: true,
        authoredBy: 'correction',
        reviewedBy: null,
        reviewedAt: null,
      });
    }
    // The text the assistant searches and cites.
    const required = await db.select().from(s.requiredDocuments).where(eq(s.requiredDocuments.opportunityId, row.id));
    await db.delete(s.documentChunks).where(eq(s.documentChunks.opportunityId, row.id));
    await db.delete(s.documents).where(eq(s.documents.opportunityId, row.id));
    const built = programmeDocument({ ...o, docs: o.docs.length ? o.docs : required.map((d) => ({ name: [d.name, d.nameBn] as const, required: d.required })) }, row.id, row.organizationId, new Date());
    await db.insert(s.documents).values(built.document);
    await db.insert(s.documentChunks).values(built.chunks);
  }

  /* ---- sample deadlines ---- */
  const dated = await db
    .select({ id: s.opportunities.id, slug: s.opportunities.slug, deadline: s.opportunities.deadline, verifiedBy: s.opportunities.verifiedBy })
    .from(s.opportunities)
    .where(isNotNull(s.opportunities.deadline));
  const sample = dated.filter((d) => SAMPLE_DEADLINES.includes(d.slug) && !d.verifiedBy);
  console.log(`\nsample deadlines to remove: ${sample.length}`);
  for (const d of sample) {
    changes += 1;
    console.log(`  ${d.slug}: ${d.deadline!.toISOString().slice(0, 10)} -> none`);
    if (apply) await db.update(s.opportunities).set({ deadline: null, updatedAt: new Date() }).where(eq(s.opportunities.id, d.id));
  }

  /* ---- legal aid helpline outside the programme record ---- */
  const places = await db
    .select()
    .from(s.serviceLocations)
    .where(or(like(s.serviceLocations.phone, '%16430%'), like(s.serviceLocations.officeHours, '%16430%'), like(s.serviceLocations.officeHoursBn, '%১৬৪৩০%')));
  console.log(`\nlegal aid offices still showing 16430: ${places.length}`);
  if (places[0]) console.log(`  hours was: ${places[0].officeHours}\n  hours new: ${newLine(places[0].officeHours ?? '')}`);
  for (const p of places) {
    changes += 1;
    if (!apply) continue;
    await db
      .update(s.serviceLocations)
      .set({
        phone: p.phone ? newLine(p.phone) : p.phone,
        officeHours: p.officeHours ? newLine(p.officeHours) : p.officeHours,
        officeHoursBn: p.officeHoursBn ? newLine(p.officeHoursBn) : p.officeHoursBn,
      })
      .where(eq(s.serviceLocations.id, p.id));
  }
  const orgs = (await db.select().from(s.organizations)).filter((o) =>
    OLD_LINE.test(`${o.contactPhone} ${o.description} ${o.descriptionBn}`),
  );
  console.log(`organisations still showing 16430: ${orgs.length}`);
  for (const o of orgs) {
    changes += 1;
    if (!apply) continue;
    await db
      .update(s.organizations)
      .set({
        contactPhone: o.contactPhone ? newLine(o.contactPhone) : o.contactPhone,
        description: o.description ? newLine(o.description) : o.description,
        descriptionBn: o.descriptionBn ? newLine(o.descriptionBn) : o.descriptionBn,
      })
      .where(eq(s.organizations.id, o.id));
  }

  console.log(changes === 0 ? '\nNothing to change.' : apply ? '\nDone.' : '\nNothing was written. Run again with --apply.');
  sqlClient.close();
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
