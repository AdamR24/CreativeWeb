<script lang="ts">
	import { goto } from '$app/navigation';
	import { api } from '#lib/api/client';
	import type { BinaryOut } from '#lib/api/types';
	import { session } from '#lib/session.svelte';
	import { TerminalEngine } from '#lib/terminal/engine.svelte';
	import Terminal from '#lib/terminal/Terminal.svelte';
	import { dispatchViewer, type ViewerCtx } from '#lib/terminal/viewerCommands';
	import { completeInput } from '#lib/terminal/completion';
	import { commandNames } from '#lib/terminal/commands';
	import DirectoriesTable from '#lib/viewer/DirectoriesTable.svelte';
	import ExportsTable from '#lib/viewer/ExportsTable.svelte';
	import ImportsTable from '#lib/viewer/ImportsTable.svelte';
	import SectionsTable from '#lib/viewer/SectionsTable.svelte';
	import Summary from '#lib/viewer/Summary.svelte';
	import { rowKeys, type TabName } from '#lib/viewer/rows';

	let { data } = $props();

	const engine = new TerminalEngine();
	engine.setCompleter((input) => completeInput(input, commandNames, engine.knownIds));

	let binary = $state<BinaryOut | null>(null);
	let status = $state<'loading' | 'ready' | 'error'>('loading');
	let activeTab = $state<TabName>('sections');
	let selectedRow = $state(0);
	let expandedSections = $state<number[]>([]);
	let collapsedDlls = $state<string[]>([]);

	const tabs: TabName[] = ['sections', 'directories', 'imports', 'exports'];

	$effect(() => {
		const id = data.id;
		let cancelled = false;
		status = 'loading';
		api.getBinary(id)
			.then((result) => {
				if (cancelled) return;
				if (!result.binary) {
					status = 'error';
					return;
				}
				binary = result.binary;
				status = 'ready';
				engine.rememberIds([result.binary.id]);
			})
			.catch(() => {
				if (!cancelled) status = 'error';
			});
		return () => {
			cancelled = true;
		};
	});

	const rows = $derived(binary ? rowKeys(activeTab, binary) : []);
	const selectedKey = $derived(rows[selectedRow] ?? null);

	const ctx: ViewerCtx = {
		engine,
		api,
		session,
		get binary() {
			return binary;
		},
		navigate: (path) => {
			void goto(path);
		},
		setTab: (tab) => {
			activeTab = tab;
			selectedRow = 0;
		}
	};
	engine.setDispatcher((line) => dispatchViewer(ctx, line));

	function toggleSection(index: number) {
		expandedSections = expandedSections.includes(index)
			? expandedSections.filter((entry) => entry !== index)
			: [...expandedSections, index];
	}

	function toggleDll(dll: string) {
		collapsedDlls = collapsedDlls.includes(dll)
			? collapsedDlls.filter((entry) => entry !== dll)
			: [...collapsedDlls, dll];
	}

	function onKeydown(event: KeyboardEvent) {
		const target = event.target as HTMLElement;
		if (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA') return;
		if (event.key === 'q' || event.key === 'Escape') {
			event.preventDefault();
			void goto('/');
		} else if (event.key === 'Tab') {
			event.preventDefault();
			const next = tabs[(tabs.indexOf(activeTab) + 1) % tabs.length];
			activeTab = next;
			selectedRow = 0;
		} else if (event.key === 'j' || event.key === 'ArrowDown') {
			event.preventDefault();
			selectedRow = Math.min(selectedRow + 1, rows.length - 1);
		} else if (event.key === 'k' || event.key === 'ArrowUp') {
			event.preventDefault();
			selectedRow = Math.max(selectedRow - 1, 0);
		} else if (event.key === 'Enter') {
			const key = rows[selectedRow];
			if (key?.startsWith('sec:')) {
				toggleSection(Number(key.slice(4)));
			} else if (key?.startsWith('dll:')) {
				toggleDll(key.slice(4));
			}
		}
	}
</script>

<svelte:window onkeydown={onKeydown} />

<div class="viewer">
	<div class="viewer-main">
		{#if status === 'loading'}
			<p class="status-line">loading {data.id}...</p>
		{:else if status === 'error' || !binary}
			<div class="status-line">
				<span class="seg seg-error">not found.</span>
				<a class="seg seg-link" href="/">back</a>
			</div>
		{:else}
			<div class="viewer-titleline">
				<a class="seg seg-link" href="/">back</a>
				<span>{binary.name}</span>
				<span class="seg seg-dim">sha256:{binary.file.sha256.slice(0, 8)}</span>
			</div>
			<div class="viewer-columns">
				<aside class="viewer-side">
					<Summary {binary} />
				</aside>
				<section class="viewer-panels">
					<nav class="tabs">
						{#each tabs as tab (tab)}
							<button
								class="tab {activeTab === tab ? 'tab-active' : ''}"
								onclick={() => {
									activeTab = tab;
									selectedRow = 0;
								}}
							>
								{tab}
							</button>
						{/each}
					</nav>
					{#if activeTab === 'sections'}
						<SectionsTable
							sections={binary.analysis.sections}
							{selectedKey}
							expanded={expandedSections}
							ontoggle={toggleSection}
							onselect={(index) => {
								if (!binary) return;
								const idx = binary.analysis.sections.findIndex((section) => section.index === index);
								if (idx >= 0) selectedRow = idx;
							}}
						/>
					{:else if activeTab === 'directories'}
						<DirectoriesTable directories={binary.analysis.directories} {selectedKey} />
					{:else if activeTab === 'imports'}
						<ImportsTable
							imports={binary.analysis.imports}
							{selectedKey}
							collapsed={collapsedDlls}
							ontoggledll={toggleDll}
						/>
					{:else}
						<ExportsTable exports={binary.analysis.exports} {selectedKey} />
					{/if}
				</section>
			</div>
		{/if}
	</div>
	<div class="viewer-bar">
		<Terminal {engine} compact />
	</div>
</div>

<style>
	.viewer {
		flex: 1;
		min-height: 0;
		display: flex;
		flex-direction: column;
	}
	.viewer-main {
		flex: 1;
		min-height: 0;
		overflow: auto;
		padding: 1rem;
	}
	.viewer-columns {
		display: grid;
		grid-template-columns: minmax(16rem, 22rem) 1fr;
		gap: 1rem;
		align-items: start;
	}
	.viewer-titleline {
		display: flex;
		gap: 1rem;
		align-items: baseline;
		margin-bottom: 0.8rem;
	}
	.viewer-side {
		background: var(--bg-raise);
		border: 1px solid rgba(214, 218, 226, 0.12);
		padding: 0.8rem;
		font-size: 13px;
	}
	.viewer-panels {
		min-width: 0;
	}
	.tabs {
		display: flex;
		gap: 0.25rem;
		margin-bottom: 0.6rem;
	}
	.tab {
		padding: 0.15rem 0.8rem;
		color: var(--fg-dim);
		border: 1px solid rgba(214, 218, 226, 0.12);
	}
	.tab-active {
		color: var(--fg);
		border-color: var(--link);
	}
	.viewer-bar {
		border-top: 1px solid rgba(214, 218, 226, 0.12);
		background: var(--bg-raise);
	}
	.status-line {
		color: var(--fg-dim);
		display: flex;
		gap: 1rem;
		align-items: baseline;
	}
</style>
