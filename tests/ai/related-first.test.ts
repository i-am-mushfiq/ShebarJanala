import { describe, expect, it } from 'vitest';
import { relatedFirst, UNRELATED_BELOW } from '@/modules/ai/relevance';

describe('relatedFirst', () => {
  const ranked = ['mental-health', 'farm-inputs', 'bank-account', 'crop-rehab'];
  const order = (probabilities: [string, number][]) => relatedFirst(ranked, (id) => id, new Map(probabilities));

  it('moves clearly unrelated programmes down, keeping the order inside each group', () => {
    expect(order([['mental-health', 0.01], ['farm-inputs', 0.9], ['bank-account', 0.05], ['crop-rehab', 0.99]]))
      .toEqual(['farm-inputs', 'crop-rehab', 'mental-health', 'bank-account']);
  });

  it('leaves borderline and unjudged programmes where the ranker put them', () => {
    expect(order([['mental-health', UNRELATED_BELOW]])).toEqual(ranked);
    expect(order([])).toEqual(ranked);
  });
});
