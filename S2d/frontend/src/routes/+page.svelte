<script lang="ts">
	import { untrack } from 'svelte';
	import { goto } from '$app/navigation';
	import { api } from '#lib/api/client';
	import { session } from '#lib/session.svelte';
	import { BOOT_KEY, playBoot } from '#lib/terminal/boot';
	import { completeInput } from '#lib/terminal/completion';
	import { commandNames, dispatch, uploadFiles, type CommandCtx } from '#lib/terminal/commands';
	import { TerminalEngine } from '#lib/terminal/engine.svelte';
	import Terminal from '#lib/terminal/Terminal.svelte';
	import { wsManager } from '#lib/ws/manager.svelte';

	const engine = new TerminalEngine();
	engine.loadHistory();
	engine.setCompleter((input) => completeInput(input, commandNames, engine.knownIds));

	let fileInput = $state<HTMLInputElement | null>(null);
	let pendingPrivate = $state(false);

	const ctx: CommandCtx = {
		engine,
		api,
		session,
		navigate: (path) => {
			void goto(path);
		},
		requestUpload: (priv) => {
			pendingPrivate = priv;
			fileInput?.click();
		}
	};

	engine.setDispatcher((line) => dispatch(ctx, line));

	$effect(() => {
		if (engine.prompting) return;
		engine.prompt = `${session.username ?? 'guest'}@bc:~$ `;
	});

	$effect(() => {
		void session.refresh();
		wsManager.connect();
		return wsManager.onMessage((message) => engine.print(`[ws] ${message}`, 'dim'));
	});

	$effect(() => {
		let skipped = false;
		const onKey = () => {
			skipped = true;
		};
		untrack(() => {
			const bootKey = sessionStorage.getItem(BOOT_KEY) === '1';
			if (!bootKey) {
				engine.booting = true;
				window.addEventListener('keydown', onKey);
			}
			const finish = () => {
				sessionStorage.setItem(BOOT_KEY, '1');
				engine.print(`  session: ${session.username ?? 'guest'}`, 'dim');
				engine.print(`  ws: ${wsManager.status}`, 'dim');
				engine.blank();
				engine.booting = false;
			};
			const running = bootKey
				? playBoot(engine, { sleep: () => Promise.resolve(), typeMs: 0, isSkipped: () => true })
				: playBoot(engine, {
						sleep: (ms) => new Promise((resolve) => setTimeout(resolve, ms)),
						isSkipped: () => skipped
					});
			void running.then(finish);
		});
		return () => {
			skipped = true;
			window.removeEventListener('keydown', onKey);
		};
	});

	function onDragOver(event: DragEvent) {
		event.preventDefault();
	}

	function onDrop(event: DragEvent) {
		event.preventDefault();
		const files = Array.from(event.dataTransfer?.files ?? []);
		if (files.length > 0) void uploadFiles(ctx, files, false);
	}

	function onPickFiles(event: Event) {
		const input = event.currentTarget as HTMLInputElement;
		const files = Array.from(input.files ?? []);
		input.value = '';
		if (files.length > 0) void uploadFiles(ctx, files, pendingPrivate);
	}
</script>

<svelte:window ondragover={onDragOver} ondrop={onDrop} />

<Terminal {engine} />
<input bind:this={fileInput} type="file" multiple hidden onchange={onPickFiles} />
