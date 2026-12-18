<script lang="ts">
	import { toHex } from '#lib/format';
	import type { DirectoryOut } from '#lib/api/types';

	let { directories, selectedKey = null }: { directories: DirectoryOut[]; selectedKey: string | null } = $props();
</script>

{#if directories.length === 0}
	<p class="dim-note">no directories.</p>
{:else}
	<table class="grid-table">
		<thead>
			<tr>
				<th>#</th>
				<th>name</th>
				<th>va</th>
				<th>size</th>
			</tr>
		</thead>
		<tbody>
			{#each directories as directory (directory.index)}
				<tr class:selected={`dir:${directory.index}` === selectedKey}>
					<td>{directory.index}</td>
					<td>{directory.name}</td>
					<td>{toHex(directory.va)}</td>
					<td>{directory.size}</td>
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
