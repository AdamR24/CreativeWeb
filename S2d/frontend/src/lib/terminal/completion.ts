export interface CompletionResult {
	value: string;
	candidates: string[];
}

export function commonPrefix(items: string[]): string {
	if (items.length === 0) return '';
	let prefix = items[0];
	for (const item of items) {
		while (!item.startsWith(prefix)) {
			prefix = prefix.slice(0, -1);
		}
	}
	return prefix;
}

function firstToken(input: string): string {
	const space = input.indexOf(' ');
	return space === -1 ? input : input.slice(0, space);
}

function completeToken(input: string, values: string[]): CompletionResult | null {
	const matches = values.filter((value) => value.startsWith(input));
	if (matches.length === 0) return null;
	if (matches.length === 1 || matches.includes(input)) {
		return { value: `${matches.includes(input) ? input : matches[0]} `, candidates: [] };
	}
	const shared = commonPrefix(matches);
	if (shared.length > input.length) {
		return { value: shared, candidates: [] };
	}
	return { value: input, candidates: matches };
}

export function completeFirstToken(input: string, names: string[]): CompletionResult | null {
	if (input.includes(' ')) return null;
	return completeToken(input, names);
}

export function completeSecondToken(input: string, values: string[]): CompletionResult | null {
	if (!input.includes(' ')) return null;
	const rest = input.slice(input.indexOf(' ') + 1);
	if (rest.includes(' ')) return null;
	const matches = values.filter((value) => value.startsWith(rest));
	if (matches.length === 0) return null;
	if (matches.length === 1 || matches.includes(rest)) {
		return { value: `${firstToken(input)} ${matches.includes(rest) ? rest : matches[0]}`, candidates: [] };
	}
	return { value: input, candidates: matches };
}

export function completeInput(input: string, commandNames: string[], knownIds: string[]): CompletionResult | null {
	if (!input.includes(' ')) return completeFirstToken(input, commandNames);
	const first = firstToken(input);
	if (first === 'open' || first === 'view') return completeSecondToken(input, knownIds);
	return null;
}
