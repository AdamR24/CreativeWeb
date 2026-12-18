export type WsStatus = 'offline' | 'connecting' | 'online';

type Listener = (message: string) => void;

const INITIAL_RETRY_MS = 1000;
const MAX_RETRY_MS = 30000;

function defaultResolveUrl(): string {
	if (typeof location === 'undefined') return '';
	const protocol = location.protocol === 'https:' ? 'wss' : 'ws';
	return `${protocol}://${location.host}/api/v1/ws`;
}

export class WsManager {
	status = $state<WsStatus>('offline');

	private socket: WebSocket | null = null;
	private retryDelayMs = INITIAL_RETRY_MS;
	private retryTimer: ReturnType<typeof setTimeout> | null = null;
	private listeners: Listener[] = [];
	private resolveUrl: () => string;

	constructor(resolveUrl: () => string = defaultResolveUrl) {
		this.resolveUrl = resolveUrl;
	}

	connect(): void {
		if (this.socket || typeof WebSocket === 'undefined') return;
		this.status = 'connecting';
		const socket = new WebSocket(this.resolveUrl());
		this.socket = socket;
		socket.onopen = () => {
			this.status = 'online';
			this.retryDelayMs = INITIAL_RETRY_MS;
		};
		socket.onmessage = (event: MessageEvent) => {
			const text = typeof event.data === 'string' ? event.data : '';
			if (text.length === 0) return;
			for (const listener of this.listeners) listener(text);
		};
		socket.onclose = () => {
			if (this.socket !== socket) return;
			this.socket = null;
			this.status = 'offline';
			this.scheduleRetry();
		};
		socket.onerror = () => {
			if (this.socket !== socket) return;
			socket.close();
		};
	}

	disconnect(): void {
		if (this.retryTimer) {
			clearTimeout(this.retryTimer);
			this.retryTimer = null;
		}
		const socket = this.socket;
		if (socket) {
			socket.onopen = null;
			socket.onclose = null;
			socket.onmessage = null;
			socket.onerror = null;
			socket.close();
		}
		this.socket = null;
		this.status = 'offline';
	}

	onMessage(listener: Listener): () => void {
		this.listeners.push(listener);
		return () => {
			this.listeners = this.listeners.filter((entry) => entry !== listener);
		};
	}

	private scheduleRetry(): void {
		if (this.retryTimer) return;
		this.retryTimer = setTimeout(() => {
			this.retryTimer = null;
			this.connect();
		}, this.retryDelayMs);
		this.retryDelayMs = Math.min(this.retryDelayMs * 2, MAX_RETRY_MS);
	}
}

export const wsManager = new WsManager();
