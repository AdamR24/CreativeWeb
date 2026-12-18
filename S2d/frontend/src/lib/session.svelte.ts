import { api } from '#lib/api/client';

export class SessionStore {
	username = $state<string | null>(null);
	loaded = $state(false);

	get loggedIn(): boolean {
		return this.username !== null;
	}

	async refresh(): Promise<void> {
		try {
			const me = await api.me();
			this.username = me.username;
		} catch {
			this.username = null;
		} finally {
			this.loaded = true;
		}
	}

	clear(): void {
		this.username = null;
	}
}

export const session = new SessionStore();
