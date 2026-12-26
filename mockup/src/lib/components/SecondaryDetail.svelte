<script lang="ts">
  import { notesAt, type Level, type Sentence } from '#lib/types.ts';

  let { sentence, index, level }: {
    sentence: Sentence;
    index: number;
    level: Level;
  } = $props();

  const correction = $derived(sentence.correction);
  const idiom = $derived(sentence.idiom);
  const inIdiom = $derived(Boolean(idiom?.words.includes(index)));
  const examples = $derived((sentence.examples ?? []).filter((example) => notesAt([{ text: '', min: example.min }], level).length));
</script>

<section class="panel secondary" aria-labelledby="context-title">
  <div class="panel-topline">
    <h2 id="context-title">Beyond the word</h2>
    <span class="context-label">Context & connections</span>
  </div>
  <div class="context-grid">
    {#if correction}
      <section class={{ 'context-block': true, correction: true, 'error-active': correction.word === index }}>
        <h3>
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3 18 17H2L10 3Z" /><path d="M10 8v4m0 2v.1" /></svg>
          Error correction
        </h3>
        {#if correction.word === index}
          <p class="correction-line"><span lang="fi">{sentence.words[index].surface}</span><svg viewBox="0 0 24 12" aria-hidden="true"><path d="M1 6h21m-4-4 4 4-4 4" /></svg><strong lang="fi">{correction.fix}</strong></p>
          {#each notesAt(correction.notes, level) as note (note.text)}<p>{note.text}</p>{/each}
        {:else}
          <p class="quiet">Select <button type="button" class="word-reference" disabled>{sentence.words[correction.word].surface}</button> to see what needs correcting and why.</p>
        {/if}
      </section>
    {/if}

    {#if idiom && inIdiom}
      <section class="context-block idiom">
        <h3>
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8 4H3v12h5m4-12h5v12h-5" /></svg>
          Phrase meaning
        </h3>
        <strong class="idiom-label" lang="fi">{idiom.label}</strong>
        {#each notesAt(idiom.notes, level) as note (note.text)}<p>{note.text}</p>{/each}
      </section>
    {/if}

    {#if examples.length}
      <section class="context-block examples">
        <h3>
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 4h10a3 3 0 0 1 3 3v9H6a3 3 0 0 1-3-3V4Z" /><path d="M6 8h6m-6 3h6" /></svg>
          Related examples
        </h3>
        <ul>
          {#each examples as example (example.finnish)}
            <li><span lang="fi">{example.finnish}</span><b>{example.english}</b><small>{example.note}</small></li>
          {/each}
        </ul>
      </section>
    {/if}
  </div>
</section>

<style>
  .panel { min-height: 0; padding: 1rem 1.3rem; overflow-y: auto; border: 1px solid var(--line); border-radius: var(--radius); background: var(--paper); scrollbar-width: thin; scrollbar-color: var(--line-strong) transparent; }
  .panel-topline { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: 0.7rem; }
  h2 { margin: 0; color: var(--teal); font-size: 0.75rem; font-weight: 750; letter-spacing: 0.11em; text-transform: uppercase; }
  .context-label { color: var(--ink-faint); font-size: 0.73rem; }
  .context-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr)); gap: 1.4rem; }
  .context-block + .context-block { padding-left: 1.4rem; border-left: 1px solid var(--line); }
  h3 { display: flex; align-items: center; gap: 0.4rem; margin: 0 0 0.5rem; color: var(--ink); font-size: 0.8rem; font-weight: 700; }
  h3 svg { width: 0.95rem; fill: none; stroke: var(--teal); stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.4; }
  p { margin: 0.25rem 0; color: var(--ink-soft); font-size: 0.83rem; line-height: 1.5; }
  p.quiet { color: var(--ink-faint); }
  .correction h3 svg { stroke: var(--error); }
  .correction-line { display: flex; align-items: center; gap: 0.55rem; margin-bottom: 0.4rem; }
  .correction-line > span { color: var(--error); text-decoration: line-through; }
  .correction-line svg { width: 1.2rem; fill: none; stroke: var(--ink-faint); stroke-width: 1.2; }
  .correction-line strong { color: var(--teal-dark); font-family: var(--font-display); font-size: 1.05rem; }
  .word-reference { padding: 0; border: 0; background: none; color: var(--error); font: inherit; }
  .idiom-label { display: block; margin-bottom: 0.25rem; color: var(--teal); font-size: 0.8rem; font-weight: 650; }
  ul { display: flex; flex-direction: column; gap: 0.55rem; margin: 0; padding: 0; list-style: none; }
  li { display: flex; flex-direction: column; gap: 0.08rem; }
  li > span { color: var(--ink); font-family: var(--font-display); font-size: 0.98rem; font-weight: 550; }
  li b { color: var(--ink-muted); font-size: 0.75rem; font-weight: 500; }
  li small { color: var(--ink-faint); font-size: 0.73rem; line-height: 1.4; }
  @media (max-width: 760px) {
    .panel { padding: 1rem; border-radius: 1rem 1rem 0 0; }
    .context-grid { grid-template-columns: 1fr; gap: 0.9rem; }
    .context-block + .context-block { padding: 0.8rem 0 0; border-top: 1px solid var(--line); border-left: 0; }
  }
</style>
