import * as s from '@/lib/db/schema';
import type { db as database } from '@/lib/db/client';
import { chunkText, termFrequencies, estimateTokens } from '@/modules/knowledge/tokenizer';
import { addDays } from '@/lib/format/dates';
import { SEED_ORGANIZATIONS } from './organizations';
import type { SeedOpportunity } from './helpers';

/**
 * Writes one authored programme: the record, its rules and documents, and the
 * text the assistant searches and cites. Used by the full seed and by
 * `scripts/add-programmes.ts`.
 */
export async function insertProgramme(
  db: typeof database,
  o: SeedOpportunity,
  organizationId: string,
  now: Date,
): Promise<{ id: string; chunks: number }> {
  const id = crypto.randomUUID();

  await db.insert(s.opportunities).values({
    id,
    organizationId,
    title: o.title[0],
    titleBn: o.title[1],
    slug: o.slug,
    category: o.category,
    summary: o.summary[0],
    summaryBn: o.summary[1],
    description: o.description[0],
    descriptionBn: o.description[1],
    benefits: o.benefits[0],
    benefitsBn: o.benefits[1],
    benefitAmount: o.benefitAmount ?? null,
    benefitPeriod: o.benefitPeriod ?? null,
    applicationProcess: o.steps.map((step, index) => ({ step: index + 1, en: step[0], bn: step[1] })),
    deadline: o.deadlineInDays === undefined ? null : addDays(now, o.deadlineInDays),
    recurrence: o.recurrence ?? 'none',
    status: 'open',
    coverageDistricts: [...(o.coverage ?? [])],
    officialUrl: o.sourceUrl ?? null,
    applyUrl: o.applyUrl ?? null,
    processingTimeDays: o.processingTime?.[0] ?? null,
    renewalMonths: o.renewalMonths ?? null,
    lifeEvents: [...o.lifeEvents],
    tags: [...o.tags],
    viewCount: 0,
    saveCount: 0,
    applicationCount: 0,
    verificationStatus: o.sourceCheck?.status ?? 'unverified_sample',
    sourceUrl: o.sourceUrl ?? null,
    sourceNote: o.sourceNote?.[0] ?? null,
    lastVerifiedAt: null,
    verifiedBy: null,
    reviewIntervalDays: 180,
    version: 1,
  });

  if (o.rules) {
    await db.insert(s.eligibilityRules).values({
      opportunityId: id,
      ruleJson: o.rules,
      priority: 0,
      version: 1,
      active: true,
      authoredBy: 'seed',
      reviewedBy: null,
      reviewedAt: null,
    });
  }

  if (o.docs.length > 0) {
    await db.insert(s.requiredDocuments).values(
      o.docs.map((doc, index) => ({
        opportunityId: id,
        name: doc.name[0],
        nameBn: doc.name[1],
        required: doc.required ?? true,
        issuingAuthority: doc.authority?.[0] ?? null,
        issuingAuthorityBn: doc.authority?.[1] ?? null,
        commonMistake: doc.mistake?.[0] ?? null,
        commonMistakeBn: doc.mistake?.[1] ?? null,
        tip: doc.tip?.[0] ?? null,
        tipBn: doc.tip?.[1] ?? null,
        validityMonths: doc.validityMonths ?? null,
        sortOrder: index,
      })),
    );
  }

  const built = programmeDocument(o, id, organizationId, now);
  await db.insert(s.documents).values(built.document);
  if (built.chunks.length > 0) await db.insert(s.documentChunks).values(built.chunks);

  return { id, chunks: built.chunks.length };
}

/**
 * One synthetic document per programme, holding the full bilingual text. This is
 * what the RAG layer cites, so it must contain everything the LLM is permitted
 * to state: benefits, steps, and document requirements.
 */
export function programmeDocument(o: SeedOpportunity, id: string, organizationId: string, now: Date) {
  const documentId = crypto.randomUUID();
  const bodyEn = [
    `# ${o.title[0]}`,
    o.summary[0],
    o.description[0],
    `## Benefits\n${o.benefits[0]}`,
    `## How to apply\n${o.steps.map((st, i) => `${i + 1}. ${st[0]}`).join('\n')}`,
    `## Documents needed\n${o.docs.map((d) => `- ${d.name[0]}${d.required === false ? ' (optional)' : ''}`).join('\n')}`,
  ].join('\n\n');
  const bodyBn = [
    `# ${o.title[1]}`,
    o.summary[1],
    o.description[1],
    `## সুবিধা\n${o.benefits[1]}`,
    `## আবেদনের ধাপ\n${o.steps.map((st, i) => `${i + 1}. ${st[1]}`).join('\n')}`,
    `## প্রয়োজনীয় কাগজপত্র\n${o.docs.map((d) => `- ${d.name[1]}${d.required === false ? ' (ঐচ্ছিক)' : ''}`).join('\n')}`,
  ].join('\n\n');

  const document: typeof s.documents.$inferInsert = {
    id: documentId,
    opportunityId: id,
    organizationId,
    title: o.title[0],
    titleBn: o.title[1],
    sourceType: 'manual_entry',
    sourceUrl: o.sourceUrl ?? null,
    publisher: SEED_ORGANIZATIONS.find((x) => x.key === o.org)?.name[0] ?? null,
    publishedAt: null,
    retrievedAt: now,
    checksum: null,
    version: 1,
    licenseNote:
      'Authored summary of a publicly described government or NGO programme. Not a reproduction of an official circular.',
    textContent: `${bodyEn}\n\n---\n\n${bodyBn}`,
    embeddingStatus: 'skipped',
    verificationStatus: o.sourceCheck?.status ?? 'unverified_sample',
    stale: false,
    deadLink: false,
  };

  // Bangla and English chunks are stored separately so a Bangla query
  // retrieves Bangla text to cite, and vice versa.
  const chunks: (typeof s.documentChunks.$inferInsert)[] = [...chunkText(bodyEn), ...chunkText(bodyBn)].map(
    (content, index) => ({
      documentId,
      opportunityId: id,
      chunkIndex: index,
      content,
      tokenCount: estimateTokens(content),
      embedding: null,
      embeddingModel: null,
      termFrequencies: termFrequencies(content),
      metadata: { slug: o.slug, category: o.category, title: o.title[0], titleBn: o.title[1] },
    }),
  );
  return { document, chunks };
}
