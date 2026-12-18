<script lang="ts">
	import '../app.css';
	import '../theme.css';
	import { session } from '#lib/session.svelte';
	import { wsManager } from '#lib/ws/manager.svelte';

	let { children } = $props();

	$effect(() => {
		session.refresh();
		wsManager.connect();
	});
</script>

<div class="crt">
	<header class="topbar">
		<a class="brand" href="/">BinComp</a>
		<span class="topbar-session">{session.username ?? 'guest'}</span>
		<span class="ws-status ws-{wsManager.status}">ws: {wsManager.status}</span>
	</header>
	<main>
		{@render children()}
	</main>
</div>
