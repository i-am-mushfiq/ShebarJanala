import type { Metadata } from 'next';
import { setRequestLocale } from 'next-intl/server';
import { LegalPage } from '@/components/legal/LegalPage';
import { env } from '@/lib/config/env';
import { DELETE_ACCOUNT } from '@/lib/legal/content';

type Props = { params: Promise<{ locale: string }> };

const pick = (locale: string) => DELETE_ACCOUNT[locale === 'en' ? 'en' : 'bn'];

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return { title: pick((await params).locale).title };
}

/** Public: outside the signed-in `(app)` group. */
export default async function DeleteAccountPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  return <LegalPage document={pick(locale)} contactEmail={env.SUPPORT_EMAIL} />;
}

export const dynamic = 'force-dynamic';
