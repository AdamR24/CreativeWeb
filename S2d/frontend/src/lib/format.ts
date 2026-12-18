export function formatSize(bytes: number): string {
	if (bytes < 1024) return `${bytes} B`;
	const units = ['KB', 'MB', 'GB'];
	let value = bytes;
	let unit = 'B';
	for (const next of units) {
		if (value < 1024) break;
		value /= 1024;
		unit = next;
	}
	return `${value.toFixed(1)} ${unit}`;
}

export function toHex(value: number, width = 0): string {
	const digits = Math.max(width, value.toString(16).length, 1);
	return `0x${value.toString(16).padStart(digits, '0')}`;
}

export function formatDate(iso: string): string {
	const date = new Date(iso);
	if (Number.isNaN(date.getTime())) return iso;
	return date.toISOString().slice(0, 10);
}

export function padCell(text: string, width: number): string {
	if (text.length > width) return text.slice(0, width);
	return text.padEnd(width);
}

export function shortId(id: string): string {
	return id.slice(0, 8);
}
