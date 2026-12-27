import type { Dependency, Feature, GlossaryTerm, Sentence, WordNote } from './types';

export type FieldStatus = 'unverified' | 'reviewed' | 'unavailable' | 'not-needed' | 'available' | 'not-applicable';

export type AnalysisRequest = {
  sourceLanguage: string;
  targetLanguage: string;
  text: string;
  nonce?: string;
};

export type NormalizedToken = {
  index: number;
  surface: string;
  start: number;
  end: number;
  normalizedSurface: string;
  lemma: { value: string; status: FieldStatus; evidence: string[] };
  pos: { value: string; status: FieldStatus; evidence: string[] };
  features: { value: Record<string, string>; status: FieldStatus; evidence: string[] };
  dependency: { head: number | null; relation: string; status: FieldStatus; evidence: string[] };
  grammar: { value: GlossaryTerm | null; status: FieldStatus; evidence: string[] };
  form: { notes: WordNote[]; status: FieldStatus; conceptIds: string[] };
  gloss: { value: string | null; status: FieldStatus; resourceId: string | null };
  spoken: { form: string | null; notes: WordNote[]; status: FieldStatus; resourceId?: string };
};

export type NormalizedAnalysis = {
  schemaVersion: string;
  requestId: string;
  sourceLanguage: string;
  targetLanguage: string;
  text: string;
  status: 'partial';
  normalization: {
    status: FieldStatus;
    text: string | null;
    resourceId: string;
    mappings: Array<{ originalStart: number; originalEnd: number; normalizedStart: number; normalizedEnd: number; source: string; target: string }>;
  };
  tokens: NormalizedToken[];
  relations: Array<{
    tokens: number[];
    direction: Dependency['direction'];
    governor: number;
    dependent: number;
    conceptId: string;
    explanation: WordNote;
    status: FieldStatus;
    evidence: string[];
  }>;
  idioms: Array<{ id: string; words: number[]; label: string; notes: WordNote[] }>;
  corrections: Array<{ word: number; fix: string; notes: WordNote[]; status: FieldStatus; evidence: string[]; ruleId: string }>;
  examples: NonNullable<Sentence['examples']>;
  translation: { value: string | null; status: FieldStatus; reason: string };
  fieldStatus: Record<string, FieldStatus>;
  warnings: string[];
  resources: Record<string, string>;
};

export type CompatibleWord = {
  surface: string;
  gloss: string | null;
  lemma: string | null;
  grammar?: GlossaryTerm;
  form: WordNote[];
  relations?: Dependency[];
  spoken?: { form: string; notes: WordNote[] };
};

export type CompatibleSentence = Omit<Sentence, 'english' | 'words'> & {
  english: string | null;
  words: CompatibleWord[];
  analysisStatus: NormalizedAnalysis['fieldStatus'];
  requestId: string;
};

function features(result: NormalizedAnalysis): Feature[] {
  const values: Feature[] = [];
  if (result.tokens.some((token) => token.grammar.status === 'reviewed')) values.push('case');
  if (result.idioms.length > 0) values.push('idiom');
  if (result.tokens.some((token) => token.spoken.status === 'reviewed')) values.push('spoken');
  if (result.corrections.length > 0) values.push('error');
  return values;
}

export function toCompatibleSentence(result: NormalizedAnalysis): CompatibleSentence {
  const idiom = result.fieldStatus.idioms === 'reviewed' ? result.idioms[0] : undefined;
  const correction = result.fieldStatus.corrections === 'reviewed' && result.corrections.length === 1 ? result.corrections[0] : undefined;
  const examples = result.fieldStatus.idioms === 'reviewed' && result.examples.length > 0 ? result.examples : undefined;
  return {
    id: result.requestId,
    finnish: result.text,
    english: result.translation.status === 'reviewed' ? result.translation.value : null,
    standardFinnish: result.normalization.status === 'available' && result.normalization.text !== null ? result.normalization.text : undefined,
    features: features(result),
    words: result.tokens.map((token) => ({
      surface: token.surface,
      gloss: token.gloss.status === 'reviewed' ? token.gloss.value : null,
      lemma: token.lemma.status === 'reviewed' ? token.lemma.value : null,
      grammar: token.grammar.status === 'reviewed' && token.grammar.value ? token.grammar.value : undefined,
      form: token.form.status === 'reviewed' ? token.form.notes : [],
      relations: result.relations.filter((relation) => relation.status === 'reviewed' && relation.tokens.includes(token.index)).map((relation) => ({
        target: relation.tokens[0] === token.index ? relation.tokens[1] : relation.tokens[0],
        direction: relation.direction,
        explanation: relation.explanation
      })),
      spoken: token.spoken.status === 'reviewed' && token.spoken.form ? { form: token.spoken.form, notes: token.spoken.notes } : undefined
    })),
    idiom,
    correction,
    examples,
    analysisStatus: result.fieldStatus,
    requestId: result.requestId
  };
}
