import type { AuthResult, GetResult, ListResult, MeResult, UploadResult } from './types';

export class ApiError extends Error {
	readonly status: number;

	constructor(status: number, message: string) {
		super(message);
		this.status = status;
	}
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
	let res: Response;
	try {
		res = await fetch(path, { credentials: 'same-origin', ...init });
	} catch {
		throw new ApiError(0, 'backend unreachable - is the API running?');
	}
	let body: unknown = null;
	try {
		body = await res.json();
	} catch {
		body = null;
	}
	const record = body as { success?: boolean; message?: string } | null;
	if (!res.ok || record?.success === false) {
		throw new ApiError(res.status, record?.message ?? `request failed (${res.status})`);
	}
	return body as T;
}

function jsonPost(payload: unknown): RequestInit {
	return {
		method: 'POST',
		headers: { 'content-type': 'application/json' },
		body: JSON.stringify(payload)
	};
}

export const api = {
	register(username: string, password: string): Promise<AuthResult> {
		return request('/api/v1/auth/register', jsonPost({ username, password }));
	},
	login(username: string, password: string): Promise<AuthResult> {
		return request('/api/v1/auth/login', jsonPost({ username, password }));
	},
	me(): Promise<MeResult> {
		return request('/api/v1/auth/me');
	},
	logout(): Promise<AuthResult> {
		return request('/api/v1/auth/logout');
	},
	upload(file: File, priv: boolean): Promise<UploadResult> {
		const form = new FormData();
		form.append('file', file);
		if (priv) form.append('private', 'true');
		return request('/api/v1/binary/upload', { method: 'POST', body: form });
	},
	list(): Promise<ListResult> {
		return request('/api/v1/binary/list');
	},
	getBinary(id: string): Promise<GetResult> {
		return request(`/api/v1/binary/${id}`);
	}
};
