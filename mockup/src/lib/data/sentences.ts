import type { Example, Sentence, WordNote } from '../types';

const n = (text: string, min: WordNote['min'] = 'beginner', max?: WordNote['max']): WordNote => ({ text, min, max });
const ex = (finnish: string, english: string, note: string, min: Example['min'] = 'beginner'): Example => ({ finnish, english, note, min });

export const sentences: Sentence[] = [
  {
    id: 'two-cats',
    finnish: 'Minulla on kaksi kissaa.',
    english: 'I have two cats.',
    features: ['case'],
    words: [
      {
        surface: 'Minulla', gloss: 'I have (literally: at me)', lemma: 'minä', grammar: 'case',
        form: [
          n('Minulla means “at me”. Finnish uses this form to say who has something.'),
          n('The ending -lla marks location on or possession by someone.', 'intermediate'),
          n('The adessive singular minulla marks the possessor in an existential possession clause.', 'advanced')
        ],
        relations: [{ target: 1, direction: 'governs', explanation: n('The ownership pattern links Minulla to on. Minulla names the possessor; on states that something exists.') }],
        spoken: { form: 'mulla', notes: [n('Minulla often becomes mulla in everyday speech.'), n('The first vowel is lost: minulla → mulla.', 'intermediate'), n('This is the adessive form of the common spoken first-person pronoun mä.', 'advanced')] }
      },
      {
        surface: 'on', gloss: 'is / there is', lemma: 'olla',
        form: [n('On is the “is” form of olla. Here it helps express possession.'), n('It is third-person singular present tense and does not change for the owner.', 'intermediate')],
        relations: [{ target: 0, direction: 'governs', explanation: n('On points back to Minulla: the ownership pattern requires the possessor to have the -lla ending.') }]
      },
      {
        surface: 'kaksi', gloss: 'two', lemma: 'kaksi',
        form: [n('Kaksi means two. A number above one makes the following noun singular.'), n('The numeral remains nominative while it governs singular partitive in the noun.', 'intermediate', 'advanced')],
        relations: [{ target: 3, direction: 'governs', explanation: n('Kaksi points to kissaa: after the number two, Finnish uses the singular form kissaa, not cats in the plural.') }]
      },
      {
        surface: 'kissaa.', gloss: 'cat (with a number)', lemma: 'kissa', grammar: 'partitive',
        form: [n('Kissaa is the singular form used after a number such as kaksi.'), n('The partitive singular follows a numeral greater than one.', 'intermediate'), n('This is partitive singular under numeral government; the whole quantity remains grammatically singular.', 'advanced')],
        relations: [{ target: 2, direction: 'depends', explanation: n('Kissaa depends on kaksi for its form: the number causes Finnish to use singular kissaa.') }]
      }
    ],
    examples: [
      ex('Minulla on yksi kissa.', 'I have one cat.', 'After yksi (one), use kissa instead of kissaa.'),
      ex('Minulla on kolme kissaa.', 'I have three cats.', 'The same number pattern works with kolme (three).', 'intermediate')
    ]
  },
  {
    id: 'to-helsinki',
    finnish: 'Menen Helsinkiin huomenna.',
    english: 'I am going to Helsinki tomorrow.',
    features: ['case'],
    words: [
      {
        surface: 'Menen', gloss: 'I go / I am going', lemma: 'mennä',
        form: [n('Menen is the “I go” form of mennä.'), n('It is first-person singular present tense. Finnish present tense can also refer to the future.', 'intermediate', 'advanced')],
        relations: [{ target: 1, direction: 'governs', explanation: n('Menen points to Helsinkiin: movement toward a city uses the “into” form.') }],
        spoken: { form: 'meen', notes: [n('Menen is often pronounced meen in speech.'), n('The middle n is lost and the remaining vowel is long.', 'intermediate'), n('The spoken form retains first-person agreement through context even without the standard ending.', 'advanced')] }
      },
      {
        surface: 'Helsinkiin', gloss: 'to Helsinki', lemma: 'Helsinki', grammar: 'illative',
        form: [n('Helsinkiin means into or to Helsinki. It answers “where to?”'), n('The illative ending marks movement toward or into a place.', 'intermediate'), n('The illative singular here has a long vowel plus -n: Helsinki + in → Helsinkiin.', 'advanced')],
        relations: [{ target: 0, direction: 'depends', explanation: n('Helsinkiin completes Menen by naming the destination of the movement.') }]
      },
      {
        surface: 'huomenna.', gloss: 'tomorrow', lemma: 'huomenna',
        form: [n('Huomenna is a time word meaning tomorrow.'), n('No preposition is needed for this time expression.', 'intermediate', 'advanced')]
      }
    ],
    examples: [ex('Menen kouluun huomenna.', 'I am going to school tomorrow.', 'Kouluun uses the same “where to?” pattern as Helsinkiin.')]
  },
  {
    id: 'waiting-for-you',
    finnish: 'Odotan sinua.',
    english: 'I am waiting for you.',
    features: ['case'],
    words: [
      {
        surface: 'Odotan', gloss: 'I wait / I am waiting', lemma: 'odottaa', grammar: 'government',
        form: [n('Odotan is the “I wait” form of odottaa.'), n('The verb odottaa requires its object to use the partitive form.', 'intermediate'), n('The lexical government of odottaa selects a partitive object, including when the wait is complete in real-world terms.', 'advanced')],
        relations: [{ target: 1, direction: 'governs', explanation: n('Odotan points to sinua: the verb odottaa requires this form of its object.') }]
      },
      {
        surface: 'sinua.', gloss: 'you (object form)', lemma: 'sinä', grammar: 'partitive',
        form: [n('Sinua is the object form used with odottaa.'), n('It is the singular partitive of sinä.', 'intermediate'), n('The pronominal partitive singular sinua is selected by odottaa rather than by an incomplete action reading.', 'advanced')],
        relations: [{ target: 0, direction: 'depends', explanation: n('Sinua depends on Odotan: the verb determines which object form Finnish needs.') }]
      }
    ],
    examples: [ex('Odotan bussia.', 'I am waiting for the bus.', 'Bussia follows the same pattern as sinua.'), ex('Odotan sinua kärsivällisesti.', 'I am waiting patiently for you.', 'The added adverb does not change the object form.', 'advanced')]
  },
  {
    id: 'find-out',
    finnish: 'Otan selvää asiasta.',
    english: 'I will find out about the matter.',
    features: ['idiom'],
    words: [
      {
        surface: 'Otan', gloss: 'I take; here: I find out', lemma: 'ottaa',
        form: [n('Otan normally means “I take”. In this phrase, the whole phrase means “find out”.'), n('It is first-person singular present tense, with a future meaning in this context.', 'intermediate', 'advanced')],
        relations: [{ target: 1, direction: 'governs', explanation: n('Otan and selvää form one expression together. Selvää keeps this fixed form in the idiom.') }],
        spoken: { form: 'otan', notes: [n('Otan usually sounds much the same in careful everyday speech.'), n('The surrounding words may be reduced, but this word has no distinct spoken form here.', 'intermediate', 'advanced')] }
      },
      {
        surface: 'selvää', gloss: 'clear; part of “find out”', lemma: 'selvä',
        form: [n('Selvää alone means clear. Do not translate it separately inside this idiom.'), n('The partitive form is fixed in the expression ottaa selvää.', 'intermediate', 'advanced')],
        relations: [{ target: 0, direction: 'depends', explanation: n('Selvää belongs to the phrase started by Otan. Its usual meaning “clear” is not the phrase meaning.') }]
      },
      {
        surface: 'asiasta.', gloss: 'about the matter', lemma: 'asia', grammar: 'elative',
        form: [n('Asiasta tells what you will find out about.'), n('The elative ending -sta is used here for the topic of finding out.', 'intermediate'), n('The idiom ottaa selvää selects an elative topic complement.', 'advanced')],
        relations: [{ target: 0, direction: 'depends', explanation: n('Asiasta completes the idiom begun by Otan: it identifies the subject of the discovery.') }]
      }
    ],
    idiom: {
      words: [0, 1], label: 'ottaa selvää = to find out',
      notes: [n('Together, ottaa selvää means “to find out”. The literal idea “take clear” does not give the natural English meaning.'), n('The object or topic uses the -sta form: ottaa selvää asiasta.', 'intermediate'), n('This is a compositional verb-particle idiom with a fixed partitive element and an elative topic complement.', 'advanced')]
    },
    examples: [ex('Selvitän asian.', 'I will clarify the matter.', 'Selvittää is related, but it is a different verb and takes a different object pattern.', 'intermediate'), ex('Otin selvää totuuden.', 'I found out the truth.', 'In the past tense, only otin changes; selvää stays fixed.', 'advanced')]
  },
  {
    id: 'in-a-hurry',
    finnish: 'Minulla on kiire.',
    english: 'I am in a hurry.',
    features: ['idiom'],
    words: [
      {
        surface: 'Minulla', gloss: 'at me; here: I', lemma: 'minä', grammar: 'case',
        form: [n('Minulla is part of the Finnish way to say that someone is in a hurry.'), n('The -lla form names the person experiencing the hurry.', 'intermediate', 'advanced')],
        relations: [{ target: 1, direction: 'governs', explanation: n('Minulla and on form the frame “at me is”. Kiire fills that frame.') }],
        spoken: { form: 'mulla', notes: [n('Everyday speech usually uses mulla instead of minulla.'), n('The shorter form has the same grammar and meaning.', 'intermediate', 'advanced')] }
      },
      {
        surface: 'on', gloss: 'is', lemma: 'olla',
        form: [n('On means is. It stays unchanged when the person in a hurry changes.'), n('It is third-person singular present tense.', 'intermediate', 'advanced')],
        relations: [{ target: 0, direction: 'governs', explanation: n('On links back to Minulla: the person experiencing the hurry takes the -lla form.') }],
        spoken: { form: 'on', notes: [n('On has the same written and spoken form in this sentence.'), n('The vowel may be short and light in rapid speech.', 'intermediate', 'advanced')] }
      },
      {
        surface: 'kiire.', gloss: 'hurry / rush', lemma: 'kiire',
        form: [n('Kiire is a noun meaning hurry. Finnish says “at me is a hurry”.'), n('It is nominative singular and does not mean an owned object here.', 'intermediate', 'advanced')],
        relations: [{ target: 1, direction: 'depends', explanation: n('Kiire completes the pattern Minulla on: the whole pattern describes being in a hurry.') }]
      }
    ],
    idiom: {
      words: [0, 1, 2], label: 'minulla on kiire = I am in a hurry',
      notes: [n('Finnish expresses hurry as “at me is a hurry”. Use the complete phrase instead of translating word by word.'), n('Change minulla to name a different person: sinulla on kiire (you are in a hurry).', 'intermediate'), n('The adessive possessor and nominative noun form a conventional experiential construction.', 'advanced')]
    },
    examples: [ex('Minulla oli kiire eilen.', 'I was in a hurry yesterday.', 'Oli puts the same expression in the past.'), ex('Minulla on kova kiire.', 'I am in a real rush.', 'Kova adds emphasis: literally “a hard hurry”.', 'advanced')]
  },
  {
    id: 'coming-soon',
    finnish: 'Minä tulen pian.',
    english: 'I will come soon.',
    features: ['spoken'],
    words: [
      {
        surface: 'Minä', gloss: 'I', lemma: 'minä',
        form: [n('Minä means I. The ending of tulen also tells us who acts, so minä can be left out.', 'beginner', 'intermediate')],
        spoken: { form: 'mä', notes: [n('In everyday speech, Minä is very often mä.'), n('The personal ending on the verb still identifies the subject when mä is omitted.', 'intermediate'), n('Mä is the widespread spoken first-person nominative; its other case forms often use the m- stem, as in mulla.', 'advanced')] }
      },
      {
        surface: 'tulen', gloss: 'I come / I will come', lemma: 'tulla',
        form: [n('Tulen is the “I come” form of tulla. It can describe the near future.'), n('It is first-person singular present tense.', 'intermediate'), n('Finnish has no separate future tense; context and pian supply the future reading.', 'advanced')],
        spoken: { form: 'tuun', notes: [n('Tulen commonly becomes tuun in speech.'), n('The l changes and the final n is retained: tulen → tuun.', 'intermediate'), n('The spoken verb reflects l–u alternation also found in other forms of tulla.', 'advanced')] }
      },
      { surface: 'pian.', gloss: 'soon', lemma: 'pian', form: [n('Pian is a time word meaning soon.'), n('Its position after the verb is neutral in this sentence.', 'intermediate', 'advanced')] }
    ],
    examples: [ex('Tulen pian kotiin.', 'I will come home soon.', 'Kotiin adds the destination “home”.')]
  },
  {
    id: 'tired',
    finnish: 'Minä olen väsynyt.',
    english: 'I am tired.',
    features: ['spoken'],
    words: [
      {
        surface: 'Minä', gloss: 'I', lemma: 'minä', form: [n('Minä means I and names the person who is tired.', 'beginner', 'intermediate')],
        spoken: { form: 'mä', notes: [n('Minä is usually mä in relaxed everyday Finnish.'), n('The pronoun can be omitted because olen already shows the subject.', 'intermediate'), n('This nominative spoken pronoun differs from its inflected stem in forms such as mulla.', 'advanced')] }
      },
      {
        surface: 'olen', gloss: 'I am', lemma: 'olla',
        form: [n('Olen is the “I am” form of olla.'), n('It is first-person singular present tense.', 'intermediate', 'advanced')],
        relations: [{ target: 2, direction: 'agrees', explanation: n('Olen and väsynyt both describe one person: I. The adjective matches the singular subject.') }],
        spoken: { form: 'oon', notes: [n('Olen commonly becomes oon in speech.'), n('The l is lost and the vowel becomes long.', 'intermediate'), n('The initial vowel and long vowel distinguish oon from the third-person spoken on.', 'advanced')] }
      },
      {
        surface: 'väsynyt.', gloss: 'tired', lemma: 'väsynyt',
        form: [n('Väsynyt describes the subject. It has the same form here regardless of gender.'), n('It is a singular adjective matching minä.', 'intermediate', 'advanced')],
        relations: [{ target: 1, direction: 'agrees', explanation: n('Väsynyt points back to the singular subject through olen: one person is tired.') }]
      }
    ],
    examples: [ex('Me olemme väsyneitä.', 'We are tired.', 'With a plural subject, use väsyneitä.', 'intermediate')]
  },
  {
    id: 'spoken-shopping',
    finnish: 'Mä meen kauppaan.',
    english: 'I am going to the shop.',
    standardFinnish: 'Minä menen kauppaan.',
    features: ['spoken'],
    words: [
      {
        surface: 'Mä', gloss: 'I (spoken Finnish)', lemma: 'minä',
        form: [
          n('Mä means I in everyday spoken Finnish. Standard written Finnish uses minä.'),
          n('Mä is the common spoken first-person pronoun. It is appropriate in relaxed speech and informal writing.', 'intermediate', 'advanced')
        ],
        spoken: {
          form: 'minä',
          notes: [
            n('Minä is the standard written form of mä.'),
            n('Both forms mean I. Mä is not slang or a grammatical error.', 'intermediate', 'advanced')
          ]
        }
      },
      {
        surface: 'meen', gloss: 'I go / I am going (spoken Finnish)', lemma: 'mennä',
        form: [
          n('Meen is the everyday spoken form of menen. The double ee marks a long vowel.'),
          n('Menen and meen are first-person singular present tense. Context can give either form a future meaning.', 'intermediate', 'advanced')
        ],
        relations: [{ target: 2, direction: 'governs', explanation: n('Meen points to kauppaan: movement toward a place uses the “into” form.') }],
        spoken: {
          form: 'menen',
          notes: [
            n('Menen is the standard written form of meen.'),
            n('In meen, the middle n disappears and the vowel becomes long: menen → meen.', 'intermediate', 'advanced')
          ]
        }
      },
      {
        surface: 'kauppaan.', gloss: 'to the shop', lemma: 'kauppa', grammar: 'illative',
        form: [
          n('Kauppaan means into or to the shop. It stays the same in spoken and standard Finnish here.'),
          n('The illative ending marks movement toward or into a place.', 'intermediate', 'advanced')
        ],
        relations: [{ target: 1, direction: 'depends', explanation: n('Kauppaan completes meen by naming the destination of the movement.') }]
      }
    ],
    examples: [
      ex('Mä meen kouluun.', 'I am going to school.', 'Meen works with other destinations, such as kouluun.'),
      ex('Minä menen kauppaan.', 'I am going to the shop.', 'This is the same sentence in standard written Finnish.')
    ]
  },
  {
    id: 'shop-error',
    finnish: 'Minä menen kaupassa.',
    english: 'Intended: I am going to the shop.',
    features: ['error'],
    words: [
      { surface: 'Minä', gloss: 'I', lemma: 'minä', form: [n('Minä is the subject: the person going.', 'beginner', 'intermediate')], spoken: { form: 'mä', notes: [n('Minä becomes mä in everyday speech.'), n('The error correction does not change the subject.', 'intermediate', 'advanced')] } },
      {
        surface: 'menen', gloss: 'I go / I am going', lemma: 'mennä',
        form: [n('Menen describes movement and needs a destination form.'), n('It is first-person singular present tense.', 'intermediate', 'advanced')],
        relations: [{ target: 2, direction: 'governs', explanation: n('Menen points to kaupassa: this is the word to correct because movement needs “into the shop”, not “in the shop”.') }],
        spoken: { form: 'meen', notes: [n('Menen often becomes meen in speech.'), n('The spoken form still needs the corrected destination kauppaan.', 'intermediate', 'advanced')] }
      },
      {
        surface: 'kaupassa.', gloss: 'in the shop (incorrect here)', lemma: 'kauppa', grammar: 'inessive',
        form: [n('Kaupassa means in the shop, but menen expresses movement toward a place.'), n('The inessive -ssa marks static location. Movement into a place needs the illative: kauppaan.', 'intermediate'), n('The locative-case mismatch is between static inessive and directional illative government.', 'advanced')],
        relations: [{ target: 1, direction: 'depends', explanation: n('Kaupassa depends on Menen. The intended movement makes kauppaan the correct destination form.') }]
      }
    ],
    correction: {
      word: 2, fix: 'kauppaan',
      notes: [n('Use kauppaan instead of kaupassa. Menen expresses movement toward the shop, so Finnish needs the “into” form.'), n('Kaupassa answers “where?”, while kauppaan answers “where to?”.', 'intermediate'), n('Replace the static inessive singular kaupassa with the directional illative singular kauppaan.', 'advanced')]
    },
    examples: [ex('Olen kaupassa.', 'I am in the shop.', 'Kaupassa is correct with static location.'), ex('Menen kauppaan.', 'I am going to the shop.', 'This is the corrected sentence.')]
  },
  {
    id: 'agreement-error',
    finnish: 'Hän menevät kouluun.',
    english: 'Intended: He or she is going to school.',
    features: ['error'],
    words: [
      {
        surface: 'Hän', gloss: 'he / she', lemma: 'hän',
        form: [n('Hän names one person, so the verb must also use its singular form.'), n('It is third-person singular and does not specify gender.', 'intermediate', 'advanced')],
        relations: [{ target: 1, direction: 'agrees', explanation: n('Hän points to menevät: the plural verb does not match this singular subject.') }],
        spoken: { form: 'se', notes: [n('In everyday speech, hän is often se when talking about a person.'), n('Se is common in speech, while hän is neutral in writing.', 'intermediate'), n('Using se does not remove singular agreement: the corrected spoken clause is se menee kouluun.', 'advanced')] }
      },
      {
        surface: 'menevät', gloss: 'they go (incorrect here)', lemma: 'mennä',
        form: [n('Menevät means they go. It cannot match the one-person subject hän.'), n('It is third-person plural; the correct third-person singular form is menee.', 'intermediate'), n('Finite subject-verb agreement requires singular menee with hän.', 'advanced')],
        relations: [{ target: 0, direction: 'agrees', explanation: n('Menevät points back to Hän. Change the verb to menee so both words refer to one person.') }]
      },
      {
        surface: 'kouluun.', gloss: 'to school', lemma: 'koulu', grammar: 'illative',
        form: [n('Kouluun is the correct destination form: to school.'), n('The illative marks movement toward school and is not part of the error.', 'intermediate', 'advanced')],
        relations: [{ target: 1, direction: 'depends', explanation: n('Kouluun completes the movement verb. Its form stays the same after menevät is corrected to menee.') }]
      }
    ],
    correction: {
      word: 1, fix: 'menee',
      notes: [n('Use menee instead of menevät. Hän means one person, and menee is the matching one-person form.'), n('Menevät would match the plural subject he (they): He menevät kouluun.', 'intermediate'), n('Replace the third-person plural finite form with third-person singular menee to restore subject-verb agreement.', 'advanced')]
    },
    examples: [ex('Hän menee kouluun.', 'He or she is going to school.', 'This is the corrected sentence.'), ex('He menevät kouluun.', 'They are going to school.', 'Menevät is correct with the plural subject he.')]
  },
  {
    id: 'cat-sleeps',
    finnish: 'Kissa nukkuu.',
    english: 'The cat is sleeping.',
    features: ['beginner'],
    words: [
      { surface: 'Kissa', gloss: 'cat / the cat', lemma: 'kissa', form: [n('Kissa is the subject: the animal doing the sleeping.', 'beginner', 'intermediate')] },
      {
        surface: 'nukkuu.', gloss: 'sleeps / is sleeping', lemma: 'nukkua',
        form: [n('Nukkuu is the “sleeps” form used with one cat.'), n('It is third-person singular present tense.', 'intermediate'), n('The long vowel marks the third-person singular present form.', 'advanced')],
        relations: [{ target: 0, direction: 'agrees', explanation: n('Nukkuu points back to Kissa: the verb matches one cat.') }],
        spoken: { form: 'nukkuu', notes: [n('Nukkuu sounds the same in this everyday sentence.'), n('The double kk and long uu remain clear in careful speech.', 'intermediate', 'advanced')] }
      }
    ],
    examples: [ex('Kissa syö.', 'The cat eats.', 'The same subject works with another verb.')]
  },
  {
    id: 'dont-understand',
    finnish: 'Minä en ymmärrä.',
    english: 'I do not understand.',
    features: ['beginner'],
    words: [
      {
        surface: 'Minä', gloss: 'I', lemma: 'minä', form: [n('Minä means I.', 'beginner', 'intermediate')],
        spoken: { form: 'mä', notes: [n('Minä usually becomes mä in speech.'), n('The negative word en still shows who the subject is.', 'intermediate'), n('The subject pronoun is optional because en carries first-person singular agreement.', 'advanced')] }
      },
      {
        surface: 'en', gloss: 'I do not', lemma: 'ei', grammar: 'connegative',
        form: [n('En makes the sentence negative and already includes the meaning “I”.'), n('En is the first-person singular negative verb; the main verb follows in a special form.', 'intermediate'), n('The finite negative auxiliary carries person, leaving ymmärrä as the connegative main verb.', 'advanced')],
        relations: [{ target: 2, direction: 'governs', explanation: n('En points to ymmärrä: after this negative word, Finnish uses ymmärrä rather than ymmärrän.') }],
        spoken: { form: 'en', notes: [n('En stays en in most everyday speech.'), n('The following main verb is the word that changes more noticeably.', 'intermediate', 'advanced')] }
      },
      {
        surface: 'ymmärrä.', gloss: 'understand', lemma: 'ymmärtää', grammar: 'connegative',
        form: [n('Ymmärrä completes en to mean “I do not understand”.'), n('After en, use this shorter form instead of ymmärrän.', 'intermediate'), n('This is the connegative form required by the negative auxiliary en.', 'advanced')],
        relations: [{ target: 1, direction: 'depends', explanation: n('Ymmärrä depends on En: the negative word determines this form of the main verb.') }],
        spoken: { form: 'ymmärrä', notes: [n('Ymmärrä often keeps this form in speech after en.'), n('In very relaxed speech sounds may be reduced, but this mock does not add a separate variant.', 'intermediate', 'advanced')] }
      }
    ],
    examples: [ex('Ymmärrän.', 'I understand.', 'Without en, the affirmative verb ends in -n.'), ex('Et ymmärrä.', 'You do not understand.', 'The negative word changes to et for one person addressed as you.', 'intermediate')]
  }
];

export const featureLabels = {
  case: 'Case & government',
  idiom: 'Idiom',
  spoken: 'Spoken Finnish',
  error: 'Error correction',
  beginner: 'Beginner friendly'
} as const;
