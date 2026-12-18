<script lang="ts">
	import type { ImportOut } from '#lib/api/types';

	let {
		imports,
		selectedKey = null,
		collapsed = [],
		ontoggledll
	}: {
		imports: ImportOut[];
		selectedKey: string | null;
		collapsed: string[];
		ontoggledll: (dll: string) => void;
	} = $props();

	interface ImportGroup {
		dll: string;
		rows: { key: string; imp: ImportOut }[];
	}

	const groups = $derived.by(() => {
		const result: ImportGroup[] = [];
		imports.forEach((imp, position) => {
			let group = result[result.length - 1];
			if (!group || group.dll !== imp.dll) {
				group = { dll: imp.dll, rows: [] };
				result.push(group);
			}
			group.rows.push({ key: `imp:${position}`, imp });
		});
		return result;
	});
</script>

{#if imports.length === 0}
	<p class="dim-note">no imports.</p>
{:else}
	<table class="grid-table">
		<thead>
			<tr>
				<th>hint</th>
				<th>ordinal</th>
				<th>name</th>
			</tr>
		</thead>
		<tbody>
			{#each groups as group (group.dll)}
				{@const isCollapsed = collapsed.includes(group.dll)}
				<!-- svelte-ignore a11y_click_events_have_key_events -->
				<tr class="group-row" onclick={() => ontoggledll(group.dll)}>
					<td colspan="3">{isCollapsed ? '[+] ' : '[-] '}{group.dll} ({group.rows.length})</td>
				</tr>
				{#each isCollapsed ? [] : group.rows as row (row.key)}
					<tr class:selected={row.key === selectedKey}>
						<td>{row.imp.hint ?? '-'}</td>
						<td>{row.imp.ordinal ?? '-'}</td>
						<td>{row.imp.name ?? `<ordinal ${row.imp.ordinal}>`}</td>
					</tr>
				{/each}
			{/each}
		</tbody>
	</table>
{/if}

<style>
	.dim-note {
		color: var(--fg-dim);
		padding: 0.5rem 0.6rem;
	}
</style>
