export interface AuthResult {
	success: boolean;
	message: string;
}

export interface MeResult {
	success: boolean;
	message: string;
	username: string | null;
}

export interface FileOut {
	sha256: string;
	md5: string;
	sha1: string;
	size: number;
}

export interface SectionOut {
	index: number;
	name: string;
	virtual_size: number;
	virtual_address: number;
	raw_size: number;
	raw_offset: number;
	characteristics: number;
	flags: string[];
	entropy: number;
}

export interface DirectoryOut {
	index: number;
	name: string;
	va: number;
	size: number;
}

export interface ImportOut {
	dll: string;
	name: string | null;
	ordinal: number | null;
	hint: number | null;
}

export interface ExportOut {
	ordinal: number;
	rva: number;
	name: string | null;
	forwarder: string | null;
}

export interface AnalysisOut {
	machine: number;
	arch: string;
	magic: string;
	timestamp: number;
	characteristics: number;
	linker_major: number;
	linker_minor: number;
	entry_point: number;
	image_base: number;
	section_alignment: number;
	file_alignment: number;
	subsystem: number;
	dll_characteristics: number;
	size_of_image: number;
	section_count: number;
	directories: DirectoryOut[];
	sections: SectionOut[];
	imports: ImportOut[];
	exports: ExportOut[];
}

export interface BinaryOut {
	id: string;
	name: string;
	private: boolean;
	owner: string | null;
	created_at: string;
	file: FileOut;
	analysis: AnalysisOut;
}

export interface UploadResult {
	success: boolean;
	message: string;
	duplicate: boolean;
	binary: BinaryOut | null;
}

export interface GetResult {
	success: boolean;
	message: string;
	binary: BinaryOut | null;
}

export interface BinaryListItem {
	id: string;
	name: string;
	sha256: string;
	size: number;
	private: boolean;
	owner: string | null;
	created_at: string;
}

export interface ListResult {
	success: boolean;
	message: string;
	own: BinaryListItem[];
	public: BinaryListItem[];
}
