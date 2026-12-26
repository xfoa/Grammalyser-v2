<script lang="ts">
  import { onMount } from 'svelte';
  import { glossary } from '#lib/glossary.ts';
  import type { GlossaryTerm } from '#lib/types.ts';

  let { term, compact = false }: { term: GlossaryTerm; compact?: boolean } = $props();
  const entry = $derived(glossary[term]);
  const tooltipId = $props.id();
  let label: HTMLButtonElement;
  let definition: HTMLSpanElement;
  let hovered = $state(false);
  let open = $derived(hovered);

  function position() {
    if (!label || !definition) return;
    definition.style.visibility = 'hidden';
    definition.style.pointerEvents = 'none';
    definition.showPopover();
    const labelRect = label.getBoundingClientRect();
    const definitionRect = definition.getBoundingClientRect();
    const margin = 8;
    const left = Math.max(margin, Math.min(window.innerWidth - definitionRect.width - margin, labelRect.left + labelRect.width / 2 - definitionRect.width / 2));
    const fitsAbove = labelRect.top >= definitionRect.height + margin + 8;
    const top = fitsAbove ? labelRect.top - definitionRect.height - 8 : Math.min(window.innerHeight - definitionRect.height - margin, labelRect.bottom + 8);
    definition.style.left = `${Math.round(left)}px`;
    definition.style.top = `${Math.round(Math.max(margin, top))}px`;
    definition.hidePopover();
    definition.style.visibility = '';
    definition.style.pointerEvents = '';
  }

  $effect(() => {
    if (!definition || !label) return;
    if (open) {
      position();
      definition.showPopover();
    } else if (definition.matches(':popover-open')) {
      definition.hidePopover();
    }
  });

  onMount(() => {
    const reposition = () => {
      if (open) position();
    };
    window.addEventListener('resize', reposition);
    window.addEventListener('scroll', reposition, true);
    return () => {
      window.removeEventListener('resize', reposition);
      window.removeEventListener('scroll', reposition, true);
    };
  });
</script>

<span class={{ term: true, compact }}>
  <button
    bind:this={label}
    type="button"
    class="term-label"
    aria-describedby={tooltipId}
    aria-expanded={open}
    onmouseenter={() => { hovered = true; }}
    onmouseleave={() => { hovered = false; }}
  >
    {entry.label}<span aria-hidden="true">?</span>
  </button>
  <span bind:this={definition} class="definition" id={tooltipId} role="tooltip" popover="manual">{entry.explanation}</span>
</span>

<style>
  .term { position: relative; display: inline-flex; vertical-align: baseline; }
  .term-label { display: inline-flex; align-items: center; gap: 0.2rem; padding: 0; border: 0; border-bottom: 1px dotted currentColor; background: transparent; color: var(--teal-dark); font: inherit; font-weight: 700; cursor: help; }
  .term-label > span { display: inline-grid; place-items: center; width: 0.9rem; height: 0.9rem; border: 1px solid currentColor; border-radius: 50%; font-size: 0.66rem; line-height: 1; }
  .definition { position: fixed; inset: 0 auto auto 0; width: max-content; max-width: min(18rem, calc(100vw - 1rem)); margin: 0; padding: 0.75rem 0.85rem; border: 0; border-radius: 0.45rem; background: var(--ink); color: var(--paper-light); font-size: 0.82rem; font-weight: 450; line-height: 1.5; white-space: normal; box-shadow: var(--shadow); overflow: visible; pointer-events: none; }
  .definition:not(:popover-open) { display: none; pointer-events: none; }
</style>
