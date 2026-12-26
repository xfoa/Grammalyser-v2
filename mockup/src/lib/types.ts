export type Level = 'beginner' | 'intermediate' | 'advanced';

export type Feature = 'case' | 'idiom' | 'spoken' | 'error' | 'beginner';

export type GlossaryTerm = 'case' | 'government' | 'partitive' | 'illative' | 'elative' | 'inessive' | 'connegative';

export type WordNote = {
  text: string;
  min: Level;
  max?: Level;
};

export type Dependency = {
  target: number;
  direction: 'governs' | 'depends' | 'agrees';
  explanation: WordNote;
};

export type Word = {
  surface: string;
  gloss: string;
  lemma: string;
  grammar?: GlossaryTerm;
  form: WordNote[];
  relations?: Dependency[];
  spoken?: {
    form: string;
    notes: WordNote[];
  };
};

export type Idiom = {
  words: number[];
  label: string;
  notes: WordNote[];
};

export type Example = {
  finnish: string;
  english: string;
  note: string;
  min: Level;
};

export type Correction = {
  word: number;
  fix: string;
  notes: WordNote[];
};

export type Sentence = {
  id: string;
  finnish: string;
  english: string;
  standardFinnish?: string;
  features: Feature[];
  words: Word[];
  idiom?: Idiom;
  examples?: Example[];
  correction?: Correction;
};

export const levelRank: Record<Level, number> = {
  beginner: 0,
  intermediate: 1,
  advanced: 2
};

export function visibleAt(note: { min: Level; max?: Level }, level: Level): boolean {
  return levelRank[level] >= levelRank[note.min] &&
    (note.max === undefined || levelRank[level] <= levelRank[note.max]);
}

export function notesAt(notes: WordNote[], level: Level): WordNote[] {
  return notes.filter((note) => visibleAt(note, level));
}
