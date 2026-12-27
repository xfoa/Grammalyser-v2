import { describe, expect, it } from 'vitest';
import { toCompatibleSentence, type NormalizedAnalysis } from './udpipe-spike-adapter';

function result(): NormalizedAnalysis {
  return {
    schemaVersion: '1.0.0-spike', requestId: 'opaque-id', sourceLanguage: 'fi', targetLanguage: 'en', text: 'Kissa nukkuu.', status: 'partial',
    normalization: { status: 'not-needed', text: null, resourceId: 'fi-static', mappings: [] },
    tokens: [
      {
        index: 0, surface: 'Kissa', start: 0, end: 5, normalizedSurface: 'Kissa',
        lemma: { value: 'kissa', status: 'reviewed', evidence: ['reviewed-lexical-entry'] },
        pos: { value: 'NOUN', status: 'unverified', evidence: ['udpipe-1'] },
        features: { value: { Case: 'Nom' }, status: 'unverified', evidence: ['udpipe-1'] },
        dependency: { head: 1, relation: 'nsubj', status: 'unverified', evidence: ['udpipe-1'] },
        grammar: { value: null, status: 'unavailable', evidence: [] },
        form: { notes: [], status: 'unavailable', conceptIds: [] },
        gloss: { value: 'cat', status: 'reviewed', resourceId: 'fi:kissa' },
        spoken: { form: null, notes: [], status: 'unavailable' }
      },
      {
        index: 1, surface: 'nukkuu', start: 6, end: 12, normalizedSurface: 'nukkuu',
        lemma: { value: 'nukkua', status: 'unverified', evidence: ['udpipe-1'] },
        pos: { value: 'VERB', status: 'unverified', evidence: ['udpipe-1'] },
        features: { value: { Number: 'Sing' }, status: 'unverified', evidence: ['udpipe-1'] },
        dependency: { head: null, relation: 'root', status: 'unverified', evidence: ['udpipe-1'] },
        grammar: { value: null, status: 'unavailable', evidence: [] },
        form: { notes: [], status: 'unavailable', conceptIds: [] },
        gloss: { value: null, status: 'unavailable', resourceId: null },
        spoken: { form: null, notes: [], status: 'unavailable' }
      }
    ],
    relations: [], idioms: [], corrections: [], examples: [],
    translation: { value: null, status: 'unavailable', reason: 'no-translation-component' },
    fieldStatus: { analysis: 'unverified', translation: 'unavailable' }, warnings: [], resources: {}
  };
}

describe('UDPipe spike compatibility adapter', () => {
  it('preserves original text and omits uncertain required fields', () => {
    const sentence = toCompatibleSentence(result());
    expect(sentence.finnish).toBe('Kissa nukkuu.');
    expect(sentence.id).toBe('opaque-id');
    expect(sentence.words[0]).toMatchObject({ surface: 'Kissa', gloss: 'cat', lemma: 'kissa' });
    expect(sentence.words[1]).toMatchObject({ surface: 'nukkuu', gloss: null, lemma: null });
    expect(sentence.english).toBeNull();
    expect(sentence.standardFinnish).toBeUndefined();
  });

  it('includes only released relations and learner resources', () => {
    const analysis = result();
    analysis.relations.push({
      tokens: [0, 1], direction: 'agrees', governor: 1, dependent: 0, conceptId: 'fi-agreement',
      explanation: { text: 'The words agree.', min: 'beginner' }, status: 'reviewed', evidence: ['reviewed-relation-mapping']
    });
    const sentence = toCompatibleSentence(analysis);
    expect(sentence.words[0].relations).toEqual([{ target: 1, direction: 'agrees', explanation: { text: 'The words agree.', min: 'beginner' } }]);
    expect(sentence.features).toEqual([]);
  });
});
