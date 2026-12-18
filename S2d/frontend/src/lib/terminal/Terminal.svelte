<script lang="ts">
	import type { TerminalEngine } from './engine.svelte';

	let { engine, compact = false }: { engine: TerminalEngine; compact?: boolean } = $props();

	let inputEl = $state<HTMLInputElement | null>(null);
	let scrollEl = $state<HTMLElement | null>(null);
	let flashing = $state(false);

	function focusInput() {
		inputEl?.focus();
	}

	$effect(() => {
		if (!engine.booting) focusInput();
	});

	function onTab() {
		const applied = engine.tabComplete();
		if (!applied) {
			flashing = true;
			setTimeout(() => {
				flashing = false;
			}, 180);
		}
	}

	function onKeydown(event: KeyboardEvent) {
		if (event.key === 'Enter') {
			event.preventDefault();
			void engine.submit();
		} else if (event.key === 'ArrowUp') {
			event.preventDefault();
			engine.historyUp();
		} else if (event.key === 'ArrowDown') {
			event.preventDefault();
			engine.historyDown();
		} else if (event.key === 'Tab') {
			event.preventDefault();
			onTab();
		} else if (event.ctrlKey && event.key === 'c') {
			event.preventDefault();
			engine.interrupt();
		} else if (event.ctrlKey && event.key === 'l') {
			event.preventDefault();
			engine.clear();
		}
	}

	$effect(() => {
		void engine.lines;
		if (scrollEl) scrollEl.scrollTop = scrollEl.scrollHeight;
	});
</script>

<div class="terminal {compact ? 'terminal-compact' : ''}" onpointerdown={focusInput}>
	<div class="terminal-scroll" bind:this={scrollEl}>
		{#each engine.lines as line (line.id)}
			<div class="terminal-line">
				{#each line.segments as segment}
					{#if segment.action}
						<button class="seg seg-{segment.kind} seg-action" onclick={segment.action}>
							{segment.text}
						</button>
					{:else}
						<span class="seg seg-{segment.kind}">{segment.text}</span>
					{/if}
				{/each}
			</div>
		{/each}
		{#if !engine.booting}
			<div class="terminal-input-row">
				<span class="seg seg-dim">{engine.prompt}</span>
				<input
					bind:this={inputEl}
					bind:value={engine.input}
					type={engine.hiddenInput ? 'password' : 'text'}
					class="terminal-input {flashing ? 'input-flash' : ''}"
					spellcheck="false"
					autocomplete="off"
					autofocus
					aria-label="terminal input"
					onkeydown={onKeydown}
				/>
			</div>
		{/if}
	</div>
</div>

<style>
	.terminal {
		height: 100%;
		display: flex;
		flex-direction: column;
		min-height: 0;
	}
	.terminal-scroll {
		flex: 1;
		overflow-y: auto;
		padding: 1rem;
		min-height: 0;
	}
	.terminal-compact .terminal-scroll {
		padding: 0.5rem;
		max-height: 12rem;
		overflow-y: auto;
		flex: none;
	}
	.terminal-line {
		white-space: pre-wrap;
		word-break: break-word;
		line-height: 1.4;
	}
	.terminal-input-row {
		display: flex;
		align-items: baseline;
	}
	.terminal-input {
		flex: 1;
		background: transparent;
		border: none;
		outline: none;
		color: var(--fg);
		font: inherit;
		caret-color: var(--fg);
		caret-shape: block;
		padding: 0;
	}
	.input-flash {
		animation: input-flash 180ms ease-out;
	}
	@keyframes input-flash {
		from {
			background: rgba(224, 108, 117, 0.35);
		}
		to {
			background: transparent;
		}
	}
</style>
