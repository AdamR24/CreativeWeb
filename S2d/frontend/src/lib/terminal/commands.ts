import { api } from '#lib/api/client';
import type { BinaryListItem, ListResult } from '#lib/api/types';
import { formatDate, formatSize, padCell, shortId } from '#lib/format';
import type { SessionStore } from '#lib/session.svelte';
import type { SegmentKind, TerminalEngine } from './engine.svelte';

export interface CommandCtx {
	engine: TerminalEngine;
	api: typeof api;
	session: SessionStore;
	navigate(path: string): void;
	requestUpload(priv: boolean): void;
}

export interface ListCtx {
	engine: TerminalEngine;
	session: Pick<SessionStore, 'loggedIn'>;
	navigate(path: string): void;
}

export interface Command {
	name: string;
	aliases?: string[];
	usage: string;
	description: string;
	run(ctx: CommandCtx, args: string[]): Promise<void> | void;
}

export const MAX_UPLOAD_BYTES = 64 * 1024 * 1024;

export function promptOnce(engine: TerminalEngine, label: string, hidden: boolean): Promise<string> {
	return new Promise((resolve) => {
		engine.beginPrompt({ label, hidden, submit: resolve });
	});
}

export function validUsername(value: string): boolean {
	return /^[A-Za-z0-9_]{5,32}$/.test(value);
}

export function validPassword(value: string): boolean {
	return value.length >= 8 && value.length <= 64;
}

export function resolveBinaryId(token: string, items: BinaryListItem[]): BinaryListItem[] {
	const lower = token.toLowerCase();
	return items.filter((item) => item.id.toLowerCase().startsWith(lower));
}

function fail(ctx: { engine: TerminalEngine }, error: unknown): void {
	ctx.engine.print(`error: ${(error as Error).message}`, 'error');
}

const help: Command = {
	name: 'help',
	aliases: ['?'],
	usage: 'help [command]',
	description: 'List all commands.',
	run(ctx, args) {
		if (args.length > 0) {
			const command = findCommand(args[0]);
			if (!command) {
				ctx.engine.print(`no help for '${args[0]}'.`, 'error');
				return;
			}
			ctx.engine.print(command.usage, 'header');
			ctx.engine.print(command.description, 'dim');
			return;
		}
		ctx.engine.print('commands:', 'header');
		for (const command of commands) {
			ctx.engine.printSegments([
				{ text: padCell(command.usage, 26), kind: 'link' },
				{ text: command.description, kind: 'dim' }
			]);
		}
	}
};

const clear: Command = {
	name: 'clear',
	usage: 'clear',
	description: 'Clear the terminal.',
	run(ctx) {
		ctx.engine.clear();
	}
};

const login: Command = {
	name: 'login',
	usage: 'login',
	description: 'Sign into your account.',
	async run(ctx) {
		const username = await promptOnce(ctx.engine, 'Username: ', false);
		if (!username) return;
		const password = await promptOnce(ctx.engine, 'Password: ', true);
		if (!password) return;
		try {
			const result = await ctx.api.login(username, password);
			ctx.engine.print(result.message, 'success');
			await ctx.session.refresh();
		} catch (error) {
			fail(ctx, error);
		}
	}
};

const register: Command = {
	name: 'register',
	usage: 'register',
	description: 'Create an account.',
	async run(ctx) {
		const username = await promptOnce(ctx.engine, 'Username: ', false);
		if (!username) return;
		if (!validUsername(username)) {
			ctx.engine.print('error: username must be 5-32 characters: letters, numbers, underscores.', 'error');
			return;
		}
		const password = await promptOnce(ctx.engine, 'Password: ', true);
		if (!password) return;
		if (!validPassword(password)) {
			ctx.engine.print('error: password must be 8-64 characters.', 'error');
			return;
		}
		try {
			const result = await ctx.api.register(username, password);
			ctx.engine.print(result.message, 'success');
			await ctx.session.refresh();
		} catch (error) {
			fail(ctx, error);
		}
	}
};

const logout: Command = {
	name: 'logout',
	usage: 'logout',
	description: 'Sign out of your account.',
	async run(ctx) {
		try {
			await ctx.api.logout();
		} catch (error) {
			fail(ctx, error);
			return;
		}
		ctx.session.clear();
		ctx.engine.print('logged out.', 'success');
	}
};

const whoami: Command = {
	name: 'whoami',
	usage: 'whoami',
	description: 'Displays your username.',
	run(ctx) {
		ctx.engine.print(ctx.session.username ?? 'guest');
	}
};

function printItems(ctx: ListCtx, items: BinaryListItem[]): void {
	ctx.engine.print(
		padCell('ID', 10) + padCell('NAME', 26) + padCell('SIZE', 10) + padCell('PRIV', 5) + padCell('OWNER', 16) + 'CREATED',
		'dim'
	);
	for (const item of items) {
		ctx.engine.printSegments([
			{ text: padCell(shortId(item.id), 10), kind: 'link', action: () => ctx.navigate(`/bin/${item.id}`) },
			{ text: padCell(item.name, 26), kind: 'default' },
			{ text: padCell(formatSize(item.size), 10), kind: 'default' },
			{ text: padCell(item.private ? '*' : '-', 5), kind: item.private ? 'warning' : 'dim' },
			{ text: padCell(item.owner ?? 'anonymous', 16), kind: 'default' },
			{ text: formatDate(item.created_at), kind: 'dim' }
		]);
	}
}

export function renderList(ctx: ListCtx, result: ListResult): void {
	if (ctx.session.loggedIn && result.own.length > 0) {
		ctx.engine.print('own:', 'header');
		printItems(ctx, result.own);
	}
	if (result.public.length > 0) {
		ctx.engine.print('public:', 'header');
		printItems(ctx, result.public);
	}
	if (result.own.length === 0 && result.public.length === 0) {
		ctx.engine.print('no binaries yet - upload one.', 'dim');
		return;
	}
	ctx.engine.rememberIds([...result.own, ...result.public].map((item) => item.id));
}

const list: Command = {
	name: 'list',
	aliases: ['ls'],
	usage: 'list',
	description: 'Show binaries.',
	async run(ctx) {
		try {
			renderList(ctx, await ctx.api.list());
		} catch (error) {
			fail(ctx, error);
		}
	}
};

export async function openBinary(
	ctx: { engine: TerminalEngine; api: typeof api; navigate(path: string): void },
	token: string | undefined
): Promise<void> {
	if (!token) {
		ctx.engine.print('usage: open <id>', 'dim');
		return;
	}
	try {
		const result = await ctx.api.list();
		const all = [...result.own, ...result.public];
		const matches = resolveBinaryId(token, all);
		if (matches.length === 1) {
			ctx.engine.rememberIds(all.map((item) => item.id));
			ctx.navigate(`/bin/${matches[0].id}`);
			return;
		}
		if (matches.length === 0) {
			ctx.engine.print('error: no binary matches that id.', 'error');
			return;
		}
		ctx.engine.print('ambiguous id - candidates:', 'warning');
		for (const match of matches) ctx.engine.print(`  ${match.id}`, 'dim');
	} catch (error) {
		fail(ctx, error);
	}
}

const open: Command = {
	name: 'open',
	aliases: ['view'],
	usage: 'open <id>',
	description: 'Open the analysis view for a binary.',
	run(ctx, args) {
		return openBinary(ctx, args[0]);
	}
};

export function validateUpload(file: { size: number }, priv: boolean, loggedIn: boolean): string | null {
	if (priv && !loggedIn) return 'error: private uploads require an account.';
	if (file.size > MAX_UPLOAD_BYTES) return 'error: file exceeds the 64 MiB upload limit.';
	return null;
}

export async function uploadFiles(ctx: CommandCtx, files: File[], priv: boolean): Promise<void> {
	for (const file of files) {
		const invalid = validateUpload(file, priv, ctx.session.loggedIn);
		if (invalid) {
			ctx.engine.print(`${file.name}: ${invalid}`, 'error');
			continue;
		}
		ctx.engine.print(`uploading ${file.name} (${formatSize(file.size)})...`, 'dim');
		try {
			const result = await ctx.api.upload(file, priv);
			if (result.binary) {
				ctx.engine.rememberIds([result.binary.id]);
				const suffix = result.duplicate ? ' (duplicate)' : '';
				ctx.engine.printSegments([
					{ text: `done${suffix}: `, kind: 'success' },
					{ text: result.binary.name, kind: 'default' },
					{
						text: ` [${shortId(result.binary.id)}]`,
						kind: 'link',
						action: () => ctx.navigate(`/bin/${result.binary!.id}`)
					}
				]);
			} else {
				ctx.engine.print(result.message, 'success');
			}
		} catch (error) {
			ctx.engine.print(`${file.name}: ${failText(error)}`, 'error');
		}
	}
}

function failText(error: unknown): string {
	return `error: ${(error as Error).message}`;
}

const upload: Command = {
	name: 'upload',
	usage: 'upload [-p]',
	description: 'Upload a file to analyze. -p = private.',
	run(ctx, args) {
		ctx.requestUpload(args.some((arg) => arg === '-p' || arg === '--private'));
	}
};

export const commands: Command[] = [help, clear, login, register, logout, whoami, list, open, upload];

export const commandNames: string[] = commands.flatMap((command) => [command.name, ...(command.aliases ?? [])]);

export function findCommand(token: string): Command | null {
	const lower = token.toLowerCase();
	return commands.find((command) => command.name === lower || (command.aliases ?? []).includes(lower)) ?? null;
}

export async function dispatch(ctx: CommandCtx, line: string): Promise<void> {
	const tokens = line.trim().split(/\s+/);
	const command = findCommand(tokens[0]);
	if (!command) {
		ctx.engine.print(`unknown command '${tokens[0]}' - type 'help'.`, 'error');
		return;
	}
	try {
		await command.run(ctx, tokens.slice(1));
	} catch (error) {
		fail(ctx, error);
	}
}
