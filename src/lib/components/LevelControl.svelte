<script lang="ts">
  import type { Level } from '#lib/types.ts';

  let { level, onchange }: { level: Level; onchange: (level: Level) => void } = $props();

  const options: { value: Level; label: string; band: string }[] = [
    { value: 'beginner', label: 'Beginner', band: 'A1-A2' },
    { value: 'intermediate', label: 'Intermediate', band: 'B1-B2' },
    { value: 'advanced', label: 'Advanced', band: 'C1-C2' }
  ];
</script>

<div class="level-control" role="group" aria-label="Explanation level">
  <span class="level-label">Your level</span>
  <div class="segments">
    {#each options as option (option.value)}
      <button
        type="button"
        class={{ selected: level === option.value }}
        aria-pressed={level === option.value}
        aria-label={`${option.label} level, ${option.band}`}
        onclick={() => onchange(option.value)}
      >
        <span>{option.label}</span>
        <small>{option.band}</small>
      </button>
    {/each}
  </div>
</div>

<style>
  .level-control { display: flex; align-items: center; gap: 0.85rem; }
  .level-label { color: var(--ink-muted); font-size: 0.8rem; font-weight: 650; letter-spacing: 0.05em; text-transform: uppercase; }
  .segments { display: flex; padding: 0.22rem; border: 1px solid var(--line); border-radius: 0.7rem; background: var(--paper); }
  button { display: flex; align-items: center; gap: 0.38rem; padding: 0.45rem 0.7rem; border: 0; border-radius: 0.48rem; background: transparent; color: var(--ink-muted); font: inherit; font-size: 0.88rem; font-weight: 620; cursor: pointer; transition: background 150ms ease, color 150ms ease; }
  button small { color: inherit; font-size: 0.7rem; font-weight: 550; opacity: 0.64; }
  button.selected { background: var(--teal); color: var(--paper-light); }
  button:hover:not(.selected) { background: var(--teal-pale); color: var(--teal-dark); }
  @media (max-width: 760px) {
    .level-control { width: 100%; flex-direction: column; gap: 0.45rem; }
    .level-label { align-self: flex-start; }
    .segments { width: 100%; }
    button { flex: 1; flex-direction: column; gap: 0.08rem; padding: 0.4rem 0.2rem; }
  }
  @media (prefers-reduced-motion: reduce) { button { transition: none; } }
</style>
