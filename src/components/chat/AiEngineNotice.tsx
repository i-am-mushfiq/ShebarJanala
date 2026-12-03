'use client';

import { useTranslations } from 'next-intl';
import { Banner } from '@/components/primitives/Banner';

/**
 * Tells the citizen when the AI service could not be reached and the answer was
 * produced from fixed rules instead.
 */
export function AiEngineNotice({
  degraded,
  className,
}: {
  readonly degraded: boolean;
  readonly className?: string;
}) {
  const t = useTranslations('chat');
  const tc = useTranslations('common');

  if (!degraded) return null;

  return (
    <Banner tone="info" statusWord={tc('appName')} className={className}>
      {t('engineDegraded')}
    </Banner>
  );
}
