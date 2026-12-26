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

  function clearSelection() {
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

<div class="workspace">
  <div class={{ 'upper-zone': true, 'has-selection': selected !== null }}>
    {#if selected !== null}
      <SecondaryDetail {sentence} index={selected} {level} />
    {:else}
      <div class="empty-panel upper-empty">
      </div>
    {/if}
  </div>

  <section class="sentence-zone" aria-labelledby="sentence-heading">
    {#if selected === null || choosingSentence}
      <div class="sentence-toolbar">
        <div class="sentence-label"><span class="small-rule"></span><h1 id="sentence-heading">Select a word to explore</h1><span class="small-rule"></span></div>
        <p class="instruction" id="word-instruction">Click to reveal idioms, related examples, and corrections</p>
      </div>
    {:else}
      <div class="sentence-toolbar selected-toolbar">
        <button type="button" class="clear-selection" aria-label="Clear word selection" onclick={clearSelection}>
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="m6 6 8 8m0-8-8 8" /></svg>
          Clear selection
        </button>
      </div>
    {/if}

    <div class="sentence-stage" id="sentence-selection">
      {#if choosingSentence}
        <div class="picker-stage">
          <SentencePicker bind:this={picker} {sentences} selectedId={sentence.id} onselect={selectSentence} oncancel={closePicker} />
        </div>
      {:else}
        <div class="sentence-content">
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
              <button bind:this={changeButton} type="button" class="change-button" title="Change sentence" aria-label="Change sentence" aria-expanded={choosingSentence} aria-controls="sentence-selection" onclick={openPicker}>
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m14.5 5.5 4 4M4 20l4.5-1 11-11a2.8 2.8 0 0 0-4-4l-11 11L4 20Z" /><path d="m13 7 4 4" /></svg>
              </button>
            </div>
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
        </div>
        <div class="selection-key">
          {#if selected === null}
            <p class="key-hint"><span class="key" aria-hidden="true">Tab</span> Move between words <span class="dot">·</span> <span class="key" aria-hidden="true">Enter</span> Select</p>
          {:else if related.length}
            <p class="highlight-key"><span class="selected-key"></span> Selected word <span class="related-key"></span> Connected by grammar</p>
          {/if}
        </div>
      {/if}
    </div>
  </section>

  <div class={{ 'lower-zone': true, 'has-selection': selected !== null }}>
    {#if selected !== null}
      <PrimaryDetail {sentence} index={selected} {level} />
    {:else}
      <div class="empty-panel lower-empty">

      </div>
    {/if}
  </div>
</div>

<style>
  .workspace { display: grid; grid-template-rows: minmax(0, 1fr) minmax(0, 18rem) minmax(0, 1.15fr); flex: 1; min-height: 0; max-width: 72rem; width: 100%; height: 100%; margin: 0 auto; gap: 0.75rem; overflow: hidden; }
  .upper-zone, .lower-zone { min-height: 0; }
  .upper-zone.has-selection, .lower-zone.has-selection { display: flex; }
  .upper-zone :global(.panel), .lower-zone :global(.panel) { width: 100%; }
  .empty-panel { display: flex; align-items: center; justify-content: center; gap: 1rem; height: 100%; padding: 1rem; border: 1px dashed var(--line); border-radius: var(--radius); color: var(--ink-faint); }
  .lower-empty { align-self: stretch; }
  .sentence-zone { position: relative; display: flex; flex-direction: column; min-height: 0; }
  .sentence-toolbar { position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0.4rem; min-height: 3.8rem; padding: 0 0.25rem; }
  .selected-toolbar { display: block; }
  .sentence-label { display: flex; align-items: center; gap: 0.55rem; }
  .small-rule { width: 1.1rem; height: 1px; background: var(--teal-soft); }
  h1 { margin: 0; color: var(--ink-muted); font-size: 0.75rem; font-weight: 650; letter-spacing: 0.1em; text-transform: uppercase; }
  .change-button { display: inline-flex; flex-shrink: 0; align-items: center; justify-content: center; align-self: center; width: 2.4rem; height: 2.4rem; margin-left: 0.45rem; padding: 0; border: 1px solid var(--line-strong); border-radius: 50%; background: var(--paper-light); box-shadow: 0 2px 5px rgb(36 45 43 / 5%); color: var(--teal-dark); cursor: pointer; transition: border-color 140ms ease, background 140ms ease, box-shadow 140ms ease; }
  .change-button:hover, .change-button[aria-expanded='true'] { border-color: var(--teal-soft); background: var(--teal-pale); box-shadow: 0 2px 7px rgb(36 45 43 / 8%); }
  .change-button svg { width: 1.15rem; fill: none; stroke: currentColor; stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.5; }
  .sentence-stage { position: relative; display: grid; flex: 1; grid-template-rows: minmax(0, 1fr) auto; align-items: center; justify-items: center; min-height: 0; padding: 0.4rem 1rem 0.25rem; }
  .sentence-content { display: flex; flex-direction: column; align-items: center; justify-content: center; width: 100%; }
  .picker-stage { display: flex; align-items: center; justify-content: center; width: 100%; min-height: 13rem; }
  .instruction { position: static; margin: 0; color: var(--ink-faint); font-size: 0.75rem; letter-spacing: 0.025em; text-align: center; }
  .sentence-row { display: flex; align-items: center; justify-content: center; width: 100%; padding: 0 0 0.35rem; }
  .sentence-words { display: flex; flex: 1; flex-wrap: wrap; align-items: center; justify-content: center; gap: 0.35rem 0.25rem; min-width: 0; }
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
  .clear-selection { position: absolute; top: 0.65rem; right: 0.25rem; display: inline-flex; align-items: center; gap: 0.3rem; padding: 0.35rem 0.45rem; border: 0; border-radius: 0.35rem; background: transparent; color: var(--ink-muted); font: inherit; font-size: 0.72rem; cursor: pointer; }
  .clear-selection:hover { background: var(--teal-pale); color: var(--teal-dark); }
  .clear-selection svg { width: 0.8rem; fill: none; stroke: currentColor; stroke-linecap: round; stroke-width: 1.5; }
  .sentence-meaning { display: flex; flex-direction: column; align-items: center; gap: 0.4rem; }
  .full-sentence { margin: 0.2rem 0 0; color: var(--ink-muted); font-family: var(--font-display); font-size: 1.08rem; font-style: italic; text-align: center; }
  .standard-finnish { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 0.45rem; margin: 0; color: var(--teal-dark); font-size: 0.8rem; text-align: center; }
  .standard-finnish > span:first-child { color: var(--ink-faint); font-size: 0.66rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; }
  .standard-finnish > span:last-child { font-family: var(--font-display); font-size: 0.95rem; }
  .selection-key { display: flex; align-items: center; justify-content: center; width: 100%; min-height: 1.95rem; }
  .key-hint, .highlight-key { display: flex; align-items: center; gap: 0.35rem; margin: 0; color: var(--ink-faint); font-size: 0.7rem; }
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
    .sentence-toolbar { min-height: 4.5rem; }
    .sentence-row { padding-top: 0; }
    .sentence-words { flex: none; gap: 0.4rem 0.2rem; width: 100%; }
    .change-button { width: 2.25rem; height: 2.25rem; }
    .word-button { font-size: clamp(1.7rem, 7vw, 2.2rem); }
    .instruction { top: auto; }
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
