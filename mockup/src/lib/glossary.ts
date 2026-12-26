import type { GlossaryTerm } from './types';

export const glossary: Record<GlossaryTerm, { label: string; explanation: string }> = {
  case: { label: 'case', explanation: 'A word ending that shows a role, such as location, possession, or direction.' },
  government: { label: 'government', explanation: 'A rule where one word requires a particular form in another word.' },
  partitive: { label: 'partitive', explanation: 'A Finnish word form often used for partial amounts, with numbers, and after certain verbs.' },
  illative: { label: 'illative', explanation: 'A Finnish word form that usually means movement into or toward a place.' },
  elative: { label: 'elative', explanation: 'A Finnish word form that can mean out of a place or identify a topic.' },
  inessive: { label: 'inessive', explanation: 'A Finnish word form that usually means being in a place.' },
  connegative: { label: 'connegative', explanation: 'The form a Finnish main verb takes after a negative word such as en.' }
};
