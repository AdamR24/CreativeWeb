import { api } from '#lib/api/client';
import type { BinaryOut } from '#lib/api/types';
import { padCell, toHex } from '#lib/format';
import type { SessionStore } from '#lib/session.svelte';
import { openBinary, renderList } from './commands';
import type { TerminalEngine } from './engine.svelte';
import type { TabName } from '#lib/viewer/rows';

export interface ViewerCtx {
	engine: TerminalEngine;
	api: typeof api;
	session: SessionStore;
	binary: BinaryOut | null;
	navigate(path: string): void;
	setTab(tab: TabName): void;
}

export interface ViewerCommand {
	name: string;
	aliases?: string[];
	usage: string;
	description: string;
	run(ctx: ViewerCtx, args: string[]): Promise<void> | void;
}

const back: ViewerCommand = {
	name: 'back',
	usage: 'back',
	description: 'Return to the terminal.',
	run(ctx) {
		ctx.navigate('/');
	}
};

const summary: ViewerCommand = {
	name: 'summary',
	usage: 'summary',
	description: 'Print the header summary.',
	run(ctx) {
		const binary = ctx.binary;
		if (!binary) {
			ctx.engine.print('error: no binary loaded.', 'error');
			return;
		}
		const a = binary.analysis;
		const rows: [string, string][] = [
			['arch', `${a.arch} (${toHex(a.machine, 4)})`],
			['magic', a.magic],
			['entry point', toHex(a.entry_point)],
			['image base', toHex(a.image_base)],
			['sections', String(a.section_count)],
			['sha256', binary.file.sha256]
		];
		for (const [name, value] of rows) {
			ctx.engine.printSegments([
				{ text: padCell(name, 14), kind: 'dim' },
				{ text: value, kind: 'default' }
			]);
		}
	}
};

const sections: ViewerCommand = {
	name: 'sections',
	usage: 'sections',
	description: 'Show the section table.',
	run(ctx) {
		ctx.setTab('sections');
	}
};

const directories: ViewerCommand = {
	name: 'directories',
	usage: 'directories',
	description: 'Show the data directory table.',
	run(ctx) {
		ctx.setTab('directories');
	}
};

const imports: ViewerCommand = {
	name: 'imports',
	usage: 'imports',
	description: 'Show the import table.',
	run(ctx) {
		ctx.setTab('imports');
	}
};

const exportsCmd: ViewerCommand = {
	name: 'exports',
	usage: 'exports',
	description: 'Show the export table.',
	run(ctx) {
		ctx.setTab('exports');
	}
};

const list: ViewerCommand = {
	name: 'list',
	aliases: ['ls'],
	usage: 'list',
	description: 'List binaries.',
	async run(ctx) {
		renderList(ctx, await ctx.api.list());
	}
};

const open: ViewerCommand = {
	name: 'open',
	aliases: ['view'],
	usage: 'open <id>',
	description: 'Open another binary.',
	run(ctx, args) {
		return openBinary(ctx, args[0]);
	}
};

const help: ViewerCommand = {
	name: 'help',
	aliases: ['?'],
	usage: 'help',
	description: 'List viewer commands.',
	run(ctx) {
		for (const command of viewerCommands) {
			ctx.engine.printSegments([
				{ text: padCell(command.usage, 18), kind: 'link' },
				{ text: command.description, kind: 'dim' }
			]);
		}
	}
};

export const viewerCommands: ViewerCommand[] = [
	back,
	summary,
	sections,
	directories,
	imports,
	exportsCmd,
	list,
	open,
	help
];

export async function dispatchViewer(ctx: ViewerCtx, line: string): Promise<void> {
	const tokens = line.trim().split(/\s+/);
	const command = viewerCommands.find(
		(entry) => entry.name === tokens[0] || (entry.aliases ?? []).includes(tokens[0])
	);
	if (!command) {
		ctx.engine.print(`unknown command '${tokens[0]}' - type 'help'.`, 'error');
		return;
	}
	try {
		await command.run(ctx, tokens.slice(1));
	} catch (error) {
		ctx.engine.print(`error: ${(error as Error).message}`, 'error');
	}
}
