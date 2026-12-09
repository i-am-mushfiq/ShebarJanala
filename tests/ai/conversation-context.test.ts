import { describe, expect, it } from 'vitest';
import { foldConversationFacts } from '@/modules/ai/evidence';
import { namedProgrammeFirst } from '@/modules/ai/conversation.service';

/**
 * Follow-up turns used to be handled as fresh searches: "I am 45" after "my
 * husband died" found nothing, and the programmes changed every turn. The
 * conversation now carries its topic, its search, and the programmes it is
 * discussing. Verified end to end on a local database (English and Bangla);
 * these tests pin the two pieces.
 */

const assistant = (plan: Record<string, unknown>) => ({ role: 'assistant', payload: { plan } });

describe('conversation context read back from earlier turns', () => {
  it('keeps the latest topic, programmes and search', () => {
    const { context } = foldConversationFacts([
      assistant({ kind: 'recommendations', lifeEvents: ['widowhood'], opportunities: [{ id: 'w' }, { id: 'v' }], retrievalQuery: 'husband died' }),
    ]);
    expect(context).toEqual({ topics: ['widowhood'], opportunityIds: ['w', 'v'], query: 'husband died' });
  });

  it('is not erased by a turn that had no topic or no programmes', () => {
    const { context } = foldConversationFacts([
      assistant({ kind: 'recommendations', lifeEvents: ['widowhood'], opportunities: [{ id: 'w' }], retrievalQuery: 'husband died' }),
      assistant({ kind: 'no_results', lifeEvents: [], opportunities: [], retrievalQuery: 'I am 45' }),
      assistant({ kind: 'greeting', lifeEvents: [] }),
    ]);
    expect(context).toEqual({ topics: ['widowhood'], opportunityIds: ['w'], query: 'husband died' });
  });

  it('moves to a new topic when the conversation does', () => {
    const { context } = foldConversationFacts([
      assistant({ kind: 'recommendations', lifeEvents: ['widowhood'], opportunities: [{ id: 'w' }], retrievalQuery: 'husband died' }),
      assistant({ kind: 'recommendations', lifeEvents: ['higher_education'], opportunities: [{ id: 's' }], retrievalQuery: 'scholarship' }),
    ]);
    expect(context).toEqual({ topics: ['higher_education'], opportunityIds: ['s'], query: 'scholarship' });
  });

  it('starts empty for a new conversation', () => {
    expect(foldConversationFacts([]).context).toEqual({ topics: [], opportunityIds: [], query: null });
  });
});

describe('a question about one programme is answered about it first', () => {
  const item = (slug: string, title: string, titleBn: string) => ({ slug, opportunity: { title, titleBn } });
  const items = [
    item('mental', 'Mental Health Treatment and Counselling', 'মানসিক স্বাস্থ্য চিকিৎসা ও কাউন্সেলিং'),
    item('legal', 'Free Government Legal Aid', 'সরকারি বিনামূল্যে আইনগত সহায়তা'),
    item('widow', 'Widow and Husband-Deserted Women Allowance', 'বিধবা ও স্বামী নিগৃহীতা মহিলা ভাতা'),
    item('jms', 'Jatiyo Mohila Sangstha Skills Training for Women', 'জাতীয় মহিলা সংস্থা দক্ষতা প্রশিক্ষণ'),
  ];
  const order = (message: string) => namedProgrammeFirst(items, message).map((i) => i.slug);

  it.each([
    ['What documents do I need for the widow allowance?'],
    ['বিধবা ভাতার জন্য কী কী কাগজ লাগবে?'],
  ])('%s', (message) => {
    expect(order(message)[0]).toBe('widow');
  });

  it('leaves the order alone when no programme is named', () => {
    expect(order('Where do I apply?')).toEqual(['mental', 'legal', 'widow', 'jms']);
  });

  it('does not let generic words pick a programme', () => {
    expect(order('Is there any government allowance or free support?')).toEqual(['mental', 'legal', 'widow', 'jms']);
  });

  it('moves nothing on a tie', () => {
    // "women" appears in two titles.
    expect(order('programmes for women')).toEqual(['mental', 'legal', 'widow', 'jms']);
  });
});
