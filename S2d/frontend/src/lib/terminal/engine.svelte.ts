import type { CompletionResult } from './completion';

export type SegmentKind = 'default' | 'dim' | 'success' | 'error' | 'warning' | 'link' | 'header';

export interface Segment {
	text: string;
	kind: SegmentKind;
	action?: () => void;
}

export interface Line {
	id: number;
	segments: Segment[];
}

export interface PromptRequest {
	label: string;
	hidden: boolean;
	submit: (value: string) => void;
}

type Dispatcher = (line: string) => Promise<void> | void;
type Completer = (input: string) => CompletionResult | null;

const HISTORY_KEY = 'bc.history';
const HISTORY_LIMIT = 200;

export class TerminalEngine {
	lines = $state.raw<Line[]>([]);
	input = $state('');
	prompt = $state('');
	hiddenInput = $state(false);
	booting = $state(false);
	knownIds = $state.raw<string[]>([]);

	private lineSeq = 0;
	private history: string[] = [];
	private historyIndex = -1;
	private draft = '';
	private promptRequest = $state.raw<PromptRequest | null>(null);
	private dispatcher: Dispatcher = () => {};
	private completer: Completer = () => null;

	setDispatcher(dispatcher: Dispatcher): void {
		this.dispatcher = dispatcher;
	}

	setCompleter(completer: Completer): void {
		this.completer = completer;
	}

	get prompting(): boolean {
		return this.promptRequest !== null;
	}

	print(text: string, kind: SegmentKind = 'default'): void {
		this.printSegments([{ text, kind }]);
	}

	printSegments(segments: Segment[]): void {
		this.lineSeq += 1;
		this.lines = [...this.lines, { id: this.lineSeq, segments }];
	}

	setLastLine(segments: Segment[]): void {
		if (this.lines.length === 0) {
			this.lineSeq += 1;
			this.lines = [{ id: this.lineSeq, segments }];
			return;
		}
		const last = this.lines[this.lines.length - 1];
		this.lines = [...this.lines.slice(0, -1), { ...last, segments }];
	}

	blank(): void {
		this.printSegments([]);
	}

	clear(): void {
		this.lines = [];
		this.lineSeq = 0;
	}

	rememberIds(ids: string[]): void {
		const merged = [...new Set([...this.knownIds, ...ids])];
		this.knownIds = merged;
	}

	beginPrompt(request: PromptRequest): void {
		this.promptRequest = request;
		this.prompt = request.label;
		this.hiddenInput = request.hidden;
		this.input = '';
	}

	abortPrompt(): void {
		const request = this.promptRequest;
		if (!request) return;
		this.promptRequest = null;
		this.prompt = '';
		this.hiddenInput = false;
		this.input = '';
		this.print('aborted.', 'dim');
		request.submit('');
	}

	interrupt(): void {
		if (this.promptRequest) {
			this.abortPrompt();
			return;
		}
		if (this.input.length > 0) {
			this.printSegments([
				{ text: this.prompt, kind: 'dim' },
				{ text: this.input, kind: 'default' },
				{ text: '^C', kind: 'dim' }
			]);
		}
		this.input = '';
	}

	async submit(): Promise<void> {
		const value = this.input;
		this.input = '';
		if (this.promptRequest) {
			if (value === '') {
				this.abortPrompt();
				return;
			}
			const request = this.promptRequest;
			this.promptRequest = null;
			this.prompt = '';
			this.hiddenInput = false;
			if (request.hidden) {
				this.print(request.label, 'dim');
			} else {
				this.printSegments([
					{ text: request.label, kind: 'dim' },
					{ text: value, kind: 'default' }
				]);
			}
			request.submit(value);
			return;
		}
		this.printSegments([
			{ text: this.prompt, kind: 'dim' },
			{ text: value, kind: 'default' }
		]);
		if (value.trim().length === 0) return;
		this.rememberHistory(value);
		await this.dispatcher(value);
	}

	historyUp(): void {
		if (this.promptRequest || this.history.length === 0) return;
		if (this.historyIndex === -1) {
			this.draft = this.input;
			this.historyIndex = this.history.length - 1;
		} else if (this.historyIndex > 0) {
			this.historyIndex -= 1;
		}
		this.input = this.history[this.historyIndex];
	}

	historyDown(): void {
		if (this.promptRequest || this.historyIndex === -1) return;
		if (this.historyIndex < this.history.length - 1) {
			this.historyIndex += 1;
			this.input = this.history[this.historyIndex];
		} else {
			this.historyIndex = -1;
			this.input = this.draft;
		}
	}

	tabComplete(): boolean {
		if (this.promptRequest) return false;
		const result = this.completer(this.input);
		if (!result) return false;
		this.input = result.value;
		if (result.candidates.length > 0) {
			this.printSegments([
				{ text: this.prompt, kind: 'dim' },
				{ text: this.input, kind: 'default' }
			]);
			this.print(result.candidates.join('   '), 'dim');
		}
		return true;
	}

	loadHistory(): void {
		try {
			const raw = localStorage.getItem(HISTORY_KEY);
			if (raw) this.history = JSON.parse(raw) as string[];
		} catch {
			this.history = [];
		}
	}

	private rememberHistory(value: string): void {
		this.history = [...this.history.filter((entry) => entry !== value), value].slice(-HISTORY_LIMIT);
		this.historyIndex = -1;
		this.draft = '';
		try {
			localStorage.setItem(HISTORY_KEY, JSON.stringify(this.history));
		} catch {
			// storage unavailable; history stays in memory only
		}
	}
}
