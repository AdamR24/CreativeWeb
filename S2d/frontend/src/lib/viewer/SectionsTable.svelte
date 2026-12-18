<script lang="ts">
	import { toHex } from '#lib/format';
	import type { SectionOut } from '#lib/api/types';

	let {
		sections,
		selectedKey = null,
		expanded = [],
		ontoggle,
		onselect
	}: {
		sections: SectionOut[];
		selectedKey: string | null;
		expanded: number[];
		ontoggle: (index: number) => void;
		onselect: (index: number) => void;
	} = $props();

	function entropyPercent(entropy: number): number {
		return Math.min(100, Math.round((entropy / 8) * 100));
	}

	function key(index: number): string {
		return `sec:${index}`;
	}
</script>

{#if sections.length === 0}
	<p class="dim-note">no sections.</p>
{:else}
	<table class="grid-table">
		<thead>
			<tr>
				<th>#</th>
				<th>name</th>
				<th>virt addr</th>
				<th>virt size</th>
				<th>raw addr</th>
				<th>raw size</th>
				<th>entropy</th>
				<th>flags</th>
			</tr>
		</thead>
		<tbody>
			{#each sections as section (section.index)}
				{@const isSelected = key(section.index) === selectedKey}
				{@const isOpen = expanded.includes(section.index)}
				<!-- svelte-ignore a11y_click_events_have_key_events -->
				<tr
					class:selected={isSelected}
					onclick={() => {
						onselect(section.index);
						ontoggle(section.index);
					}}
				>
					<td>{section.index}</td>
					<td>{section.name}</td>
					<td>{toHex(section.virtual_address)}</td>
					<td>{section.virtual_size}</td>
					<td>{toHex(section.raw_offset)}</td>
					<td>{section.raw_size}</td>
					<td>
						<span class="entropy-cell">
							<span class="entropy-bar">
								<span class="entropy-fill" style="width: {entropyPercent(section.entropy)}%"></span>
							</span>
							<span>{section.entropy.toFixed(2)}</span>
						</span>
					</td>
					<td class="cell-dim">{section.flags.join(' ')}</td>
				</tr>
				{#if isOpen}
					<tr class="detail-row">
						<td colspan="8">characteristics: {toHex(section.characteristics, 8)} - flags: {section.flags.join(', ')}</td>
					</tr>
				{/if}
			{/each}
		</tbody>
	</table>
{/if}

<style>
	.cell-dim {
		color: var(--fg-dim);
	}
	.dim-note {
		color: var(--fg-dim);
		padding: 0.5rem 0.6rem;
	}
</style>
