/* eslint-disable no-console */
import './load-env';
import { eq } from 'drizzle-orm';
import { db, initialisePragmas, sqlClient } from '../src/lib/db/client';
import * as s from '../src/lib/db/schema';
import { SEED_OFFICIAL, SEED_ORGANIZATIONS } from '../src/lib/db/seed';
import { insertProgramme } from '../src/lib/db/seed/insert-programme';

/**
 * Adds the programmes taken from official pages to an EXISTING database. It only
 * inserts: nothing is changed or deleted, and a programme whose slug is already
 * there is skipped, so it can be run again.
 *
 *   npm run db:add-programmes              show what would be added
 *   npm run db:add-programmes -- --apply   add it
 */
const apply = process.argv.includes('--apply');

async function main() {
  await initialisePragmas();
  const have = new Set((await db.select({ slug: s.opportunities.slug }).from(s.opportunities)).map((r) => r.slug));
  const missing = SEED_OFFICIAL.filter((o) => !have.has(o.slug));
  console.log(`${have.size} programmes in the database, ${missing.length} to add.`);

  for (const o of missing) {
    const org = SEED_ORGANIZATIONS.find((x) => x.key === o.org);
    if (!org) throw new Error(`Unknown organisation key "${o.org}"`);
    console.log(`  ${apply ? 'adding' : 'would add'}: ${o.title[0]}  (${org.name[0]})`);
    if (!apply) continue;

    let [row] = await db
      .select({ id: s.organizations.id })
      .from(s.organizations)
      .where(eq(s.organizations.name, org.name[0]))
      .limit(1);
    if (!row) {
      [row] = await db
        .insert(s.organizations)
        .values({
          name: org.name[0],
          nameBn: org.name[1],
          type: org.type,
          description: org.description[0],
          descriptionBn: org.description[1],
          website: org.website ?? null,
          contactPhone: org.contactPhone ?? null,
          verified: false,
          verificationStatus: 'pending_review',
        })
        .returning({ id: s.organizations.id });
    }
    await insertProgramme(db, o, row!.id, new Date());
  }

  console.log(apply ? 'Done.' : 'Nothing was written. Run again with --apply.');
  sqlClient.close();
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
