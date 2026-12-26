<script lang="ts">
  import type { Sentence } from '#lib/types.ts';

  let { sentences, selectedId, onselect, oncancel }: {
    sentences: Sentence[];
    selectedId: string;
    onselect: (id: string) => void;
    oncancel: () => void;
  } = $props();

  let selector: HTMLSelectElement;

  export function focus() {
    selector?.focus();
  }

  function handleChange(event: Event) {
    onselect((event.currentTarget as HTMLSelectElement).value);
  }

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'Escape') {
      event.preventDefault();
      oncancel();
    }
  }
</script>

<label class="sentence-picker">
  <span class="picker-label" id="sentence-picker-label">Choose a sentence</span>
  <select
    bind:this={selector}
    aria-labelledby="sentence-picker-label"
    value={selectedId}
    onchange={handleChange}
    onkeydown={handleKeydown}
  >
    {#each sentences as sentence (sentence.id)}
      <option value={sentence.id}>{sentence.finnish} — {sentence.english}</option>
    {/each}
  </select>
</label>

<style>
  .sentence-picker { display: flex; flex-direction: column; align-items: center; gap: 0.4rem; width: min(100%, 38rem); }
  .picker-label { color: var(--teal); font-size: 0.75rem; font-weight: 750; letter-spacing: 0.1em; text-transform: uppercase; }
  select { width: 100%; min-height: 2.9rem; padding: 0.6rem 2.4rem 0.6rem 0.85rem; border: 1px solid var(--line-strong); border-radius: 0.5rem; background: var(--paper-light); color: var(--ink); font: inherit; font-size: 0.95rem; line-height: 1.4; cursor: pointer; }
  select:focus-visible { outline: 3px solid #1c756b; outline-offset: 3px; }
  @media (max-width: 760px) {
    .sentence-picker { gap: 0.55rem; }
    select { font-size: 1rem; }
  }
</style>
