<script lang="ts">
  import { onMount } from 'svelte';
  import LevelControl from '#lib/components/LevelControl.svelte';
  import InteractiveSentence from '#lib/components/InteractiveSentence.svelte';
  import { sentences } from '#lib/data/sentences.ts';
  import type { Level } from '#lib/types.ts';

  const storageKey = 'grammalyser-level';
  let level = $state<Level>('beginner');
  let sentenceId = $state(sentences[0].id);

  const sentence = $derived(sentences.find((item) => item.id === sentenceId) ?? sentences[0]);

  onMount(() => {
    const saved = localStorage.getItem(storageKey);
    if (saved === 'beginner' || saved === 'intermediate' || saved === 'advanced') level = saved;
  });

  function setLevel(value: Level) {
    level = value;
    localStorage.setItem(storageKey, value);
  }

  function selectSentence(id: string) {
    sentenceId = id;
  }
</script>

<svelte:head>
  <title>{sentence.finnish} - Grammalyser</title>
  <meta name="description" content={sentence.english} />
</svelte:head>

<div class="app-shell">
  <header class="site-header">
    <div class="brand" aria-label="Grammalyser">
      <svg class="brand-mark" viewBox="0 0 34 34" aria-hidden="true"><path d="M12 8H7v18h5m10-18h5v18h-5" /><path d="M21 11c-7-5-13 7-5 11 3 1 5-1 5-4h-6" /></svg>
      <span>grammalyser<span class="brand-dot">.</span></span>
    </div>
    <div class="header-note"><span></span> Finnish for English speakers</div>
    <LevelControl {level} onchange={setLevel} />
  </header>

  <main class="analysis">
    <InteractiveSentence {sentence} {level} {sentences} onselect={selectSentence} />
  </main>

  <footer class="site-footer">
    <span>A quieter way to learn Finnish.</span>
    <span class="footer-local"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.5 2.5 4v4c0 3.2 2.2 5.5 5.5 6.8 3.3-1.3 5.5-3.6 5.5-6.8V4L8 1.5Z" /></svg> Local by design. No data leaves your browser.</span>
    <span class="edition">The curated collection <span>01 / 12</span></span>
  </footer>
</div>

<style>
  .app-shell { display: flex; flex-direction: column; width: 100%; height: 100dvh; max-width: 90rem; margin: 0 auto; padding: 0 2.4rem; }
  .site-header { display: flex; align-items: center; gap: 2rem; min-height: 5.5rem; border-bottom: 1px solid var(--line); }
  .brand { display: flex; align-items: center; gap: 0.55rem; color: var(--ink); font-family: var(--font-display); font-size: 1.45rem; font-weight: 650; letter-spacing: -0.035em; }
  .brand-mark { width: 1.8rem; fill: none; stroke: var(--teal); stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.6; }
  .brand-dot { color: var(--teal); }
  .header-note { display: flex; align-items: center; gap: 0.4rem; margin-right: auto; color: var(--ink-faint); font-size: 0.78rem; }
  .header-note > span { width: 0.35rem; height: 0.35rem; border-radius: 50%; background: var(--teal-soft); }
  main { display: flex; flex: 1; flex-direction: column; min-height: 0; }
  .site-footer { display: flex; align-items: center; justify-content: space-between; gap: 1rem; min-height: 2.9rem; border-top: 1px solid var(--line); color: var(--ink-faint); font-size: 0.72rem; }
  .footer-local { display: flex; align-items: center; gap: 0.3rem; }
  .footer-local svg { width: 0.75rem; fill: none; stroke: var(--teal-soft); stroke-linejoin: round; stroke-width: 1.2; }
  .edition { display: flex; align-items: center; gap: 0.6rem; }
  .edition > span { color: var(--teal); font-variant-numeric: tabular-nums; }
  @media (max-width: 760px) {
    .app-shell { display: block; height: auto; min-height: 100dvh; padding: 0 1rem; }
    .site-header { flex-wrap: wrap; gap: 0; padding: 0.85rem 0; }
    .brand { font-size: 1.35rem; }
    .header-note { margin-right: 0; font-size: 0.72rem; }
    .site-header :global(.level-control) { margin-top: 0.75rem; }
    main { min-height: calc(100dvh - 12.5rem); }
    .site-footer { flex-wrap: wrap; gap: 0.45rem; padding: 0.8rem 0; }
    .site-footer > span:first-child, .edition { display: none; }
  }
  @media (max-width: 420px) {
    .header-note { display: none; }
    .brand { margin: 0 auto 0 0; }
  }
</style>
