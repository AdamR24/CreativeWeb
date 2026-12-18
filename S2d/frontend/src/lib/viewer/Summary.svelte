<script lang="ts">
	import { formatDate, formatSize, toHex } from '#lib/format';
	import type { BinaryOut } from '#lib/api/types';

	let { binary }: { binary: BinaryOut } = $props();

	const a = $derived(binary.analysis);
	const compiled = $derived(formatDate(new Date(a.timestamp * 1000).toISOString()));
</script>

<h3 class="panel-title">{binary.name}</h3>
<dl class="summary">
	<dt>arch</dt>
	<dd>{a.arch} ({toHex(a.machine, 4)})</dd>
	<dt>magic</dt>
	<dd>{a.magic}</dd>
	<dt>compiled</dt>
	<dd>{compiled} ({toHex(a.timestamp)})</dd>
	<dt>entry point</dt>
	<dd>{toHex(a.entry_point)}</dd>
	<dt>image base</dt>
	<dd>{toHex(a.image_base)}</dd>
	<dt>size of image</dt>
	<dd>{formatSize(a.size_of_image)}</dd>
	<dt>sections</dt>
	<dd>{a.section_count}</dd>
	<dt>linker</dt>
	<dd>{a.linker_major}.{a.linker_minor}</dd>
	<dt>subsystem</dt>
	<dd>{toHex(a.subsystem, 4)}</dd>
	<dt>characteristics</dt>
	<dd>{toHex(a.characteristics, 4)}</dd>
	<dt>DLL characteristics</dt>
	<dd>{toHex(a.dll_characteristics, 4)}</dd>
	<dt>align (sec/file)</dt>
	<dd>{toHex(a.section_alignment)} / {toHex(a.file_alignment)}</dd>
	<dt>size</dt>
	<dd>{formatSize(binary.file.size)}</dd>
	<dt>sha256</dt>
	<dd>{binary.file.sha256}</dd>
	<dt>sha1</dt>
	<dd>{binary.file.sha1}</dd>
	<dt>md5</dt>
	<dd>{binary.file.md5}</dd>
	<dt>owner</dt>
	<dd>{binary.owner ?? 'anonymous'}{binary.private ? ' (private)' : ''}</dd>
	<dt>uploaded</dt>
	<dd>{formatDate(binary.created_at)}</dd>
</dl>
