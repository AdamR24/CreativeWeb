import type { BinaryOut, ImportOut } from '#lib/api/types';

export type TabName = 'sections' | 'directories' | 'imports' | 'exports';

export function rowKeys(tab: TabName, binary: BinaryOut): string[] {
	switch (tab) {
		case 'sections':
			return binary.analysis.sections.map((section) => `sec:${section.index}`);
		case 'directories':
			return binary.analysis.directories.map((directory) => `dir:${directory.index}`);
		case 'imports':
			return importRowKeys(binary.analysis.imports);
		case 'exports':
			return binary.analysis.exports.map((exp) => `exp:${exp.ordinal}`);
	}
}

function importRowKeys(imports: ImportOut[]): string[] {
	const keys: string[] = [];
	const seen: string[] = [];
	imports.forEach((imp, position) => {
		if (!seen.includes(imp.dll)) {
			seen.push(imp.dll);
			keys.push(`dll:${imp.dll}`);
		}
		keys.push(`imp:${position}`);
	});
	return keys;
}
