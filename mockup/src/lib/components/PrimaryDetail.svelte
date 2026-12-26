<script lang="ts">
  import Term from './Term.svelte';
  import { notesAt, type Level, type Sentence } from '#lib/types.ts';

  let { sentence, index, level }: { sentence: Sentence; index: number; level: Level } = $props();
  const word = $derived(sentence.words[index]);
  const formNotes = $derived(notesAt(word.form, level));
  const spokenNotes = $derived(word.spoken ? notesAt(word.spoken.notes, level) : []);
</script>

<section class="panel primary" aria-labelledby="word-detail-title">
  <div class="panel-topline">
    <h2 id="word-detail-title">Word detail</h2>
    <span class="position">Word {index + 1} of {sentence.words.length}</span>
  </div>
  <div class="word-heading">
    <div>
      <h3 lang="fi">{word.surface}</h3>
      <p>{word.gloss}</p>
    </div>
    <span class="lemma"><span>Base form</span><b lang="fi">{word.lemma}</b></span>
  </div>

  <div class="detail-grid">
    <section class="detail-block grammar-block">
      <h4>
        <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 3v14M4 5h8l3 3-3 3H4" /></svg>
        Grammar in this sentence
      </h4>
      {#if word.grammar}<div class="grammar-term"><Term term={word.grammar} /></div>{/if}
      {#each formNotes as note (note.text)}
        <p>{note.text}</p>
      {:else}
        <p class="quiet">No further grammar notes at this level.</p>
      {/each}
      {#if word.relations}
        {#each word.relations as relation (relation.target)}
          {#each notesAt([relation.explanation], level) as note (note.text)}
            <div class="relation-note">
              <span class="relation-key" aria-hidden="true"></span>
              <p>{note.text}</p>
            </div>
          {/each}
        {/each}
      {/if}
    </section>

    {#if word.spoken}
      <section class="detail-block spoken-block">
        <h4>
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 8v4h3l4 3V5L6 8H3Zm10-1c1 1 1 5 0 6m2-8c3 3 3 7 0 10" /></svg>
          {sentence.standardFinnish ? 'Standard written form' : 'Spoken form'}
        </h4>
        <div class="spoken-word"><span lang="fi">{word.spoken.form}</span><small>{sentence.standardFinnish ? 'in standard Finnish' : `instead of ${word.surface}`}</small></div>
        {#each spokenNotes as note (note.text)}<p>{note.text}</p>{/each}
      </section>
    {/if}
  </div>
</section>

<style>
  .panel { min-height: 0; padding: 1rem 1.3rem; overflow-y: auto; border: 1px solid var(--line); border-radius: var(--radius); background: var(--paper-light); box-shadow: 0 2px 8px rgb(36 45 43 / 3%); scrollbar-width: thin; scrollbar-color: var(--line-strong) transparent; }
  .panel-topline { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: 0.75rem; }
  h2 { margin: 0; color: var(--teal); font-size: 0.75rem; font-weight: 750; letter-spacing: 0.11em; text-transform: uppercase; }
  .position { color: var(--ink-faint); font-size: 0.73rem; }
  .word-heading { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding-bottom: 0.75rem; border-bottom: 1px solid var(--line); }
  h3 { margin: 0; font-family: var(--font-display); font-size: 1.6rem; font-weight: 600; line-height: 1.15; }
  .word-heading p { margin: 0.22rem 0 0; color: var(--ink-soft); font-size: 0.88rem; }
  .lemma { display: flex; flex-direction: column; align-items: flex-end; gap: 0.12rem; }
  .lemma > span { color: var(--ink-faint); font-size: 0.69rem; text-transform: uppercase; letter-spacing: 0.08em; }
  .lemma b { color: var(--teal); font-size: 0.88rem; font-weight: 650; }
  .detail-grid { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(11rem, 0.8fr); gap: 1.5rem; padding-top: 0.7rem; }
  .detail-grid:has(.grammar-block:only-child) { grid-template-columns: 1fr; }
  .detail-block h4 { display: flex; align-items: center; gap: 0.4rem; margin: 0 0 0.45rem; color: var(--ink); font-size: 0.8rem; font-weight: 700; }
  h4 svg { width: 0.95rem; fill: none; stroke: var(--teal); stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.4; }
  .detail-block p { margin: 0.25rem 0; color: var(--ink-soft); font-size: 0.84rem; line-height: 1.5; }
  .detail-block p.quiet { color: var(--ink-faint); font-style: italic; }
  .grammar-term { margin-bottom: 0.35rem; font-size: 0.82rem; }
  .relation-note { display: flex; align-items: flex-start; gap: 0.45rem; margin-top: 0.5rem; padding: 0.4rem 0.55rem; border-radius: 0.4rem; background: var(--teal-wash); }
  .relation-key { flex: 0 0 auto; width: 0.45rem; height: 0.45rem; margin-top: 0.28rem; border-radius: 50%; background: var(--teal-soft); }
  .spoken-block { padding-left: 1.4rem; border-left: 1px solid var(--line); }
  .spoken-word { display: flex; align-items: baseline; gap: 0.55rem; margin-bottom: 0.3rem; }
  .spoken-word > span { color: var(--teal-dark); font-family: var(--font-display); font-size: 1.3rem; font-weight: 600; }
  .spoken-word small { color: var(--ink-faint); font-size: 0.71rem; }
  @media (max-width: 760px) {
    .panel { padding: 1rem; border-radius: 1rem 1rem 0 0; box-shadow: 0 -5px 20px rgb(36 45 43 / 5%); }
    .detail-grid { grid-template-columns: 1fr; gap: 0.8rem; }
    .spoken-block { padding: 0.7rem 0 0; border-top: 1px solid var(--line); border-left: 0; }
  }
</style>
