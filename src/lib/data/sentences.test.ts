import { describe, expect, it } from 'vitest';
import { sentences } from '#lib/data/sentences.ts';
import { glossary } from '#lib/glossary.ts';
import { levelRank, notesAt, visibleAt, type Level } from '#lib/types.ts';

const levels: Level[] = ['beginner', 'intermediate', 'advanced'];

describe('curated sentence collection', () => {
  it('contains eleven unique sentences with matching text and annotations', () => {
    expect(sentences).toHaveLength(11);
    expect(new Set(sentences.map((sentence) => sentence.id)).size).toBe(sentences.length);
    for (const sentence of sentences) {
      expect(sentence.words.map((word) => word.surface).join(' ')).toBe(sentence.finnish);
      expect(sentence.words.every((word) => word.gloss && word.lemma && word.form.length)).toBe(true);
    }
  });

  it('covers the complete required feature matrix', () => {
    const count = (feature: string) => sentences.filter((sentence) => sentence.features.includes(feature as never)).length;
    expect(count('case')).toBe(3);
    expect(count('idiom')).toBe(2);
    expect(count('spoken')).toBe(2);
    expect(count('error')).toBe(2);
    expect(count('beginner')).toBe(2);
  });

  it('has valid dependency, idiom, and correction indices', () => {
    for (const sentence of sentences) {
      for (const word of sentence.words) {
        for (const relation of word.relations ?? []) {
          expect(sentence.words[relation.target]).toBeDefined();
          expect(relation.target).not.toBe(sentence.words.indexOf(word));
        }
      }
      if (sentence.idiom) {
        expect(sentence.idiom.words.length).toBeGreaterThan(1);
        for (const index of sentence.idiom.words) expect(sentence.words[index]).toBeDefined();
      }
      if (sentence.correction) {
        expect(sentence.words[sentence.correction.word]).toBeDefined();
        expect(sentence.correction.notes.length).toBeGreaterThan(0);
      }
    }
  });

  it('defines every grammar term used by a quick gloss', () => {
    for (const sentence of sentences) {
      for (const word of sentence.words) {
        if (word.grammar) expect(glossary[word.grammar]).toBeDefined();
      }
    }
  });

  it('keeps spoken forms visible and provides explanations at every level', () => {
    for (const sentence of sentences) {
      for (const word of sentence.words) {
        if (!word.spoken) continue;
        for (const level of levels) expect(notesAt(word.spoken.notes, level).length).toBeGreaterThan(0);
      }
    }
  });
});

describe('two-way complexity gating', () => {
  it('hides concepts above the selected level', () => {
    expect(visibleAt({ min: 'advanced' }, 'beginner')).toBe(false);
    expect(visibleAt({ min: 'advanced' }, 'advanced')).toBe(true);
    expect(levelRank.intermediate).toBeLessThan(levelRank.advanced);
  });

  it('hides explanations that fall below their useful level range', () => {
    expect(visibleAt({ min: 'beginner', max: 'intermediate' }, 'beginner')).toBe(true);
    expect(visibleAt({ min: 'beginner', max: 'intermediate' }, 'advanced')).toBe(false);
  });

  it('filters each content block independently', () => {
    const notes = [
      { text: 'basic', min: 'beginner' as const },
      { text: 'more detail', min: 'intermediate' as const },
      { text: 'nuance', min: 'advanced' as const }
    ];
    expect(notesAt(notes, 'beginner').map((note) => note.text)).toEqual(['basic']);
    expect(notesAt(notes, 'advanced').map((note) => note.text)).toEqual(['basic', 'more detail', 'nuance']);
  });
});
