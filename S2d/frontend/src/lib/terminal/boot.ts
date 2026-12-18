import type { TerminalEngine } from './engine.svelte';

export const BOOT_KEY = 'bc.booted';

export const BINCOMP_ART: string[] = [
	' ____    ___   _ _      ____    ___    __  __   ____  ',
	'| __ )  |_ _| | \\ | |  / ___|  / _ \\  |  \\/  | |  _ \\ ',
	'|  _ \\   | |  |  \\| | | |     | | | | | |\\/| | | |_) |',
	'| |_) |  | |  | |\\  | | |___  | |_| | | |  | | |  __/ ',
	'|____/  |___| |_| \\_|  \\____|  \\___/  |_|  |_| |_|    '
];

export interface BootStep {
	text: string;
	delayMs: number;
	typed: boolean;
}

export function bootScript(): BootStep[] {
	return [
		...BINCOMP_ART.map((line) => ({ text: line, delayMs: 55, typed: false })),
		{ text: '', delayMs: 110, typed: true },
		{ text: '\nloading...', delayMs: 150, typed: true },
		{ text: '', delayMs: 90, typed: false },
		{ text: 'pe.parser ........ [ OK ]', delayMs: 130, typed: true },
		{ text: 'api.client ....... [ OK ]', delayMs: 130, typed: true },
		{ text: 'ws.link .......... [ OK ]', delayMs: 130, typed: true },
		{ text: 'fs.uploads ....... [ OK ]', delayMs: 170, typed: true },
		{ text: '', delayMs: 110, typed: false },
		{ text: "type 'help' for available commands.", delayMs: 0, typed: true }
	];
}

export interface BootOptions {
	sleep: (ms: number) => Promise<void>;
	typeMs?: number;
	isSkipped: () => boolean;
}

export async function playBoot(engine: TerminalEngine, options: BootOptions): Promise<void> {
	const typeMs = options.typeMs ?? 8;
	for (const step of bootScript()) {
		if (step.text.length === 0) {
			engine.blank();
		} else if (step.typed) {
			engine.print('');
			let typed = '';
			for (const ch of step.text) {
				typed += ch;
				engine.setLastLine([{ text: typed, kind: 'default' }]);
				if (!options.isSkipped()) await options.sleep(typeMs);
			}
			engine.setLastLine([{ text: step.text, kind: 'default' }]);
		} else {
			engine.print(step.text, 'header');
		}
		if (!options.isSkipped()) await options.sleep(step.delayMs);
	}
	engine.booting = false;
}
