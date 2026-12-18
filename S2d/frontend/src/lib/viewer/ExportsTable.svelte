<script lang="ts">
	import { toHex } from '#lib/format';
	import type { ExportOut } from '#lib/api/types';

	let { exports, selectedKey = null }: { exports: ExportOut[]; selectedKey: string | null } = $props();
</script>

{#if exports.length === 0}
	<p class="dim-note">no exports.</p>
{:else}
	<table class="grid-table">
		<thead>
			<tr>
				<th>ordinal</th>
				<th>rva</th>
				<th>name</th>
				<th>forwarder</th>
			</tr>
		</thead>
		<tbody>
			{#each exports as exp (exp.ordinal)}
				<tr class:selected={`exp:${exp.ordinal}` === selectedKey}>
					<td>{exp.ordinal}</td>
					<td>{toHex(exp.rva)}</td>
					<td>{exp.name ?? '-'}</td>
					<td>{exp.forwarder ?? '-'}</td>
				</tr>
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
