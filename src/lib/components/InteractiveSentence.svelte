<script lang="ts">
  import PrimaryDetail from './PrimaryDetail.svelte';
  import SecondaryDetail from './SecondaryDetail.svelte';
  import SentencePicker from './SentencePicker.svelte';
  import Term from './Term.svelte';
  import { type Level, type Sentence } from '#lib/types.ts';

  let { sentence, level, sentences, onselect }: {
    sentence: Sentence;
    level: Level;
    sentences: Sentence[];
    onselect: (id: string) => void;
  } = $props();

  let selected = $state<number | null>(null);
  let choosingSentence = $state(false);
  let picker = $state<SentencePicker>();
  let changeButton = $state<HTMLButtonElement>();

  const related = $derived(selected === null ? [] : sentence.words[selected].relations?.map((relation) => relation.target) ?? []);
  const idiomActive = $derived(selected !== null && sentence.idiom?.words.includes(selected) === true);
  const errorIndex = $derived(sentence.correction?.word ?? -1);

  export function select(index: number) {
    selected = index;
  }

  function deselect(event: MouseEvent) {
    const target = event.target as Element;
    if (!target.closest('.sentence-zone') || target.closest('button, select, a, .term-label')) return;
    selected = null;
  }

  function openPicker() {
    selected = null;
    choosingSentence = true;
    requestAnimationFrame(() => picker?.focus());
  }

  function closePicker() {
    choosingSentence = false;
    requestAnimationFrame(() => changeButton?.focus());
  }

  function selectSentence(id: string) {
    if (id !== sentence.id) onselect(id);
    closePicker();
  }
</script>

<svelte:window onclick={deselect} />

<div class="workspace">
  <div class={{ 'upper-zone': true, 'has-selection': selected !== null }}>
    {#if selected !== null}
      <SecondaryDetail {sentence} index={selected} {level} />
    {:else}
      <div class="empty-panel upper-empty">
        <svg viewBox="0 0 28 28" aria-hidden="true"><path d="M5 5h18v13H12l-5 5v-5H5V5Z" /><path d="M9 10h10m-10 4h6" /></svg>
        <div><strong>A little context goes a long way.</strong><span>Select a word to reveal idioms, related examples, and corrections.</span></div>
      </div>
    {/if}
  </div>

  <section class="sentence-zone" aria-labelledby="sentence-heading">
    <div class="sentence-toolbar">
      <div class="sentence-label"><span class="small-rule"></span><h1 id="sentence-heading">Read between the words</h1></div>
    </div>

    <div class="sentence-stage" id="sentence-selection">
      {#if choosingSentence}
        <div class="picker-stage">
          <SentencePicker bind:this={picker} {sentences} selectedId={sentence.id} onselect={selectSentence} oncancel={closePicker} />
        </div>
      {:else}
        <p class="instruction" id="word-instruction">Select a word to explore</p>
        <div class="sentence-row">
          <div class="sentence-words" lang="fi" aria-describedby="word-instruction">
            {#each sentence.words as item, index (index)}
              <span class="word-unit">
                <button
                  type="button"
                  class={{ 'word-button': true, selected: selected === index, related: related.includes(index), error: index === errorIndex, 'idiom-word': idiomActive && sentence.idiom?.words.includes(index) }}
                  aria-pressed={selected === index}
                  aria-controls={selected === index ? 'quick-gloss' : undefined}
                  aria-label={`${item.surface}${index === errorIndex ? ', contains an error' : ''}. Explore this word.`}
                  onclick={() => select(index)}
                >
                  {#if idiomActive && index === sentence.idiom?.words[0]}<span class="bracket left" aria-hidden="true">[</span>{/if}
                  <span class="surface">{item.surface}</span>
                  {#if idiomActive && index === sentence.idiom?.words[sentence.idiom.words.length - 1]}<span class="bracket right" aria-hidden="true">]</span>{/if}
                  {#if index === errorIndex}<span class="error-mark" aria-hidden="true"></span>{/if}
                </button>
              </span>
            {/each}
          </div>
          <button bind:this={changeButton} type="button" class="change-button" aria-expanded={choosingSentence} aria-controls="sentence-selection" onclick={openPicker}>
            <svg viewBox="0 0 20 20" aria-hidden="true"><path d="m7 5-4 5 4 5m-4-5h9a5 5 0 0 0 5-5V4" /></svg>
            Change sentence
          </button>
        </div>
        <div class="gloss-area" aria-live="polite">
          {#if selected !== null}
            <div class="quick-gloss" id="quick-gloss" role="region" aria-label={`Quick meaning of ${sentence.words[selected].surface}`}>
              <span class="gloss-eyebrow">Quick meaning</span>
              <strong>{sentence.words[selected].gloss}</strong>
              {#if sentence.words[selected].grammar}<span class="gloss-term"><Term term={sentence.words[selected].grammar!} compact /></span>{/if}
            </div>
          {/if}
        </div>
        <div class="sentence-meaning">
          <p class="full-sentence">{sentence.english}</p>
          {#if sentence.standardFinnish}
            <p class="standard-finnish"><span>Standard Finnish</span><span lang="fi">{sentence.standardFinnish}</span></p>
          {/if}
        </div>
        {#if selected === null}
          <p class="key-hint"><span class="key" aria-hidden="true">Tab</span> Move between words <span class="dot">·</span> <span class="key" aria-hidden="true">Enter</span> Select</p>
        {:else if related.length}
          <p class="highlight-key"><span class="selected-key"></span> Selected word <span class="related-key"></span> Connected by grammar</p>
        {/if}
      {/if}
    </div>
  </section>

  <div class={{ 'lower-zone': true, 'has-selection': selected !== null }}>
    {#if selected !== null}
      <PrimaryDetail {sentence} index={selected} {level} />
    {:else}
      <div class="empty-panel lower-empty">
        <span class="empty-word" aria-hidden="true">sana</span>
        <div><strong>One word. A clearer picture.</strong><span>Meaning, grammatical form, and spoken Finnish will appear here.</span></div>
        <svg viewBox="0 0 28 28" aria-hidden="true"><path d="M14 4v15m-5-5 5 5 5-5M7 23h14" /></svg>
      </div>
    {/if}
  </div>
</div>

<style>
  .workspace { display: grid; grid-template-rows: minmax(5.5rem, 1fr) minmax(17rem, auto) minmax(9rem, 1.15fr); flex: 1; min-height: 0; max-width: 72rem; width: 100%; margin: 0 auto; gap: 0.75rem; }
  .upper-zone, .lower-zone { min-height: 0; }
  .upper-zone.has-selection, .lower-zone.has-selection { display: flex; }
  .upper-zone :global(.panel), .lower-zone :global(.panel) { width: 100%; }
  .empty-panel { display: flex; align-items: center; justify-content: center; gap: 1rem; height: 100%; padding: 1rem; border: 1px dashed var(--line); border-radius: var(--radius); color: var(--ink-faint); }
  .empty-panel > div { display: flex; flex-direction: column; gap: 0.25rem; }
  .empty-panel strong { color: var(--ink-muted); font-family: var(--font-display); font-size: 1rem; font-weight: 550; }
  .empty-panel span { font-size: 0.8rem; }
  .empty-panel svg { width: 1.5rem; fill: none; stroke: var(--line-strong); stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.2; }
  .empty-word { color: var(--teal-soft); font-family: var(--font-display); font-size: 1.6rem; font-style: italic; opacity: 0.55; }
  .lower-empty { align-self: stretch; }
  .lower-empty svg { width: 1.2rem; margin-left: 0.5rem; }
  .sentence-zone { position: relative; display: flex; flex-direction: column; min-height: 0; }
  .sentence-toolbar { display: flex; align-items: center; justify-content: center; gap: 1rem; padding: 0 0.25rem; }
  .sentence-label { display: flex; align-items: center; gap: 0.55rem; }
  .small-rule { width: 1.1rem; height: 1px; background: var(--teal-soft); }
  h1 { margin: 0; color: var(--ink-muted); font-size: 0.75rem; font-weight: 650; letter-spacing: 0.1em; text-transform: uppercase; }
  .change-button { display: inline-flex; flex-shrink: 0; align-items: center; gap: 0.45rem; padding: 0.65rem 0.8rem; border: 1px solid var(--line-strong); border-radius: 0.5rem; background: var(--paper-light); box-shadow: 0 2px 5px rgb(36 45 43 / 5%); color: var(--teal-dark); font: inherit; font-size: 0.8rem; font-weight: 650; white-space: nowrap; cursor: pointer; transition: border-color 140ms ease, background 140ms ease, box-shadow 140ms ease; }
  .change-button:hover, .change-button[aria-expanded='true'] { border-color: var(--teal-soft); background: var(--teal-pale); box-shadow: 0 2px 7px rgb(36 45 43 / 8%); }
  .change-button svg { width: 1rem; fill: none; stroke: currentColor; stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.3; }
  .sentence-stage { position: relative; display: flex; flex: 1; flex-direction: column; align-items: center; justify-content: center; min-height: 0; padding: 0.4rem 1rem 0.25rem; }
  .picker-stage { display: flex; align-items: center; justify-content: center; width: 100%; min-height: 13rem; }
  .instruction { position: absolute; top: 1.25rem; margin: 0; color: var(--ink-faint); font-size: 0.75rem; letter-spacing: 0.025em; }
  .sentence-row { display: flex; align-items: center; justify-content: center; gap: 1.25rem; width: 100%; padding: 2.5rem 0 0.35rem; }
  .sentence-words { display: flex; flex: 1; flex-wrap: wrap; justify-content: center; gap: 0.35rem 0.25rem; min-width: 0; }
  .word-unit { position: relative; display: inline-flex; }
  .word-button { position: relative; display: inline-flex; align-items: baseline; padding: 0.18rem 0.3rem; border: 0; border-radius: 0.35rem; background: transparent; color: var(--ink); font-family: var(--font-display); font-size: clamp(1.65rem, 3.25vw, 2.65rem); font-weight: 520; line-height: 1.25; letter-spacing: -0.025em; cursor: pointer; transition: background 140ms ease, color 140ms ease, box-shadow 140ms ease; }
  .word-button:hover { background: var(--paper); color: var(--teal-dark); }
  .word-button.related { background: var(--teal-pale); color: var(--teal-dark); box-shadow: inset 0 -2px 0 var(--teal-pale-strong); }
  .word-button.selected { background: var(--teal); color: var(--paper-light); box-shadow: 0 3px 0 var(--teal-dark); }
  .word-button.error:not(.selected) { color: var(--error); text-decoration: underline; text-decoration-color: var(--error); text-decoration-style: wavy; text-decoration-thickness: 1px; text-underline-offset: 0.3rem; }
  .error-mark { position: absolute; top: -0.2rem; right: -0.1rem; width: 0.36rem; height: 0.36rem; border: 2px solid var(--background); border-radius: 50%; background: var(--error); }
  .word-button.selected .error-mark { border-color: var(--teal); }
  .bracket { color: var(--teal); font-family: var(--font-body); font-size: 1.45em; font-weight: 350; line-height: 0.6; }
  .word-button.selected .bracket { color: var(--paper-light); }
  .gloss-area { display: flex; align-items: center; justify-content: center; width: 100%; min-height: 5.5rem; }
  .quick-gloss { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 0.2rem 0.7rem; max-width: min(34rem, 100%); padding: 0.65rem 1rem; border: 1px solid var(--line-strong); border-radius: 0.65rem; background: var(--paper-light); color: var(--ink); box-shadow: 0 2px 8px rgb(36 45 43 / 3%); text-align: center; }
  .gloss-eyebrow { width: 100%; color: var(--ink-faint); font-size: 0.66rem; font-weight: 700; letter-spacing: 0.09em; text-transform: uppercase; }
  .quick-gloss strong { font-size: 0.9rem; font-weight: 600; line-height: 1.45; }
  .gloss-term { font-size: 0.8rem; }
  .sentence-meaning { display: flex; flex-direction: column; align-items: center; gap: 0.4rem; }
  .full-sentence { margin: 0.2rem 0 0; color: var(--ink-muted); font-family: var(--font-display); font-size: 1.08rem; font-style: italic; text-align: center; }
  .standard-finnish { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 0.45rem; margin: 0; color: var(--teal-dark); font-size: 0.8rem; text-align: center; }
  .standard-finnish > span:first-child { color: var(--ink-faint); font-size: 0.66rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; }
  .standard-finnish > span:last-child { font-family: var(--font-display); font-size: 0.95rem; }
  .key-hint, .highlight-key { display: flex; align-items: center; gap: 0.35rem; margin: 0.65rem 0 0; color: var(--ink-faint); font-size: 0.7rem; }
  .key { padding: 0.12rem 0.27rem; border: 1px solid var(--line); border-radius: 0.25rem; background: var(--paper); font-family: var(--font-body); font-size: 0.66rem; }
  .dot { margin: 0 0.2rem; }
  .selected-key, .related-key { width: 0.55rem; height: 0.55rem; border-radius: 0.15rem; }
  .selected-key { background: var(--teal); }
  .related-key { margin-left: 0.6rem; background: var(--teal-pale-strong); }
  @media (max-width: 760px) {
    .workspace { display: flex; flex: none; flex-direction: column; min-height: 0; gap: 0.9rem; }
    .upper-zone { order: 3; flex: none; max-height: none; }
    .lower-zone { order: 2; flex: none; }
    .sentence-zone { order: 1; flex: none; min-height: 18rem; }
    .upper-zone:not(.has-selection), .lower-zone:not(.has-selection) { display: none; }
    .upper-zone.has-selection { max-height: 28rem; }
    .lower-zone.has-selection { max-height: 30rem; }
    .sentence-stage { min-height: 14.5rem; padding-right: 0; padding-left: 0; }
    .sentence-row { flex-direction: column; gap: 0.65rem; padding-top: 2.8rem; }
    .sentence-words { flex: none; gap: 0.4rem 0.2rem; width: 100%; }
    .change-button { padding: 0.55rem 0.75rem; font-size: 0.82rem; }
    .word-button { font-size: clamp(1.7rem, 7vw, 2.2rem); }
    .instruction { top: 1.4rem; }
    .gloss-area { min-height: 6.5rem; }
    .quick-gloss { max-width: calc(100vw - 2rem); }
    .empty-panel { display: none; }
    .full-sentence { font-size: 1rem; }
    .key-hint { display: none; }
    .highlight-key { margin-top: 0.65rem; }
  }
  @media (prefers-reduced-motion: reduce) {
    .word-button { transition: none; }
  }
</style>
