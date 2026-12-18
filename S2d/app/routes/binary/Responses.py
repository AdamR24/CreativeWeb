from typing import List, Optional

import msgspec

from app.utils.database.Binary import Binary, BinaryAnalysis, BinaryDirectory, BinaryExport, BinaryImport, BinarySection
from app.utils.pe.PEParser import decode_section_flags


class SectionOut(msgspec.Struct):
    index: int
    name: str
    virtual_size: int
    virtual_address: int
    raw_size: int
    raw_offset: int
    characteristics: int
    flags: List[str]
    entropy: float


class DirectoryOut(msgspec.Struct):
    index: int
    name: str
    va: int
    size: int


class ImportOut(msgspec.Struct):
    dll: str
    name: Optional[str]
    ordinal: Optional[int]
    hint: Optional[int]


class ExportOut(msgspec.Struct):
    ordinal: int
    rva: int
    name: Optional[str]
    forwarder: Optional[str]


class AnalysisOut(msgspec.Struct):
    machine: int
    arch: str
    magic: str
    timestamp: int
    characteristics: int
    linker_major: int
    linker_minor: int
    entry_point: int
    image_base: int
    section_alignment: int
    file_alignment: int
    subsystem: int
    dll_characteristics: int
    size_of_image: int
    section_count: int
    directories: List[DirectoryOut]
    sections: List[SectionOut]
    imports: List[ImportOut]
    exports: List[ExportOut]


class FileOut(msgspec.Struct):
    sha256: str
    md5: str
    sha1: str
    size: int


class BinaryOut(msgspec.Struct):
    id: str
    name: str
    private: bool
    owner: Optional[str]
    created_at: str
    file: FileOut
    analysis: AnalysisOut


class UploadResponse(msgspec.Struct):
    success: bool
    message: str
    duplicate: bool = False
    binary: Optional[BinaryOut] = None


class GetResponse(msgspec.Struct):
    success: bool
    message: str
    binary: Optional[BinaryOut] = None


class BinaryListItem(msgspec.Struct):
    id: str
    name: str
    sha256: str
    size: int
    private: bool
    owner: Optional[str]
    created_at: str


class ListResponse(msgspec.Struct):
    success: bool
    message: str
    own: List[BinaryListItem]
    public: List[BinaryListItem]


async def build_binary_response(binary: Binary) -> BinaryOut:
    await binary.fetch_related("file", "owner")
    file = binary.file
    analysis = await BinaryAnalysis.get_or_none(file=file)
    directories = await BinaryDirectory.filter(file=file).order_by("index")
    sections = await BinarySection.filter(file=file).order_by("index")
    imports = await BinaryImport.filter(file=file).order_by("index")
    exports = await BinaryExport.filter(file=file).order_by("index")
    return BinaryOut(
        id=str(binary.id),
        name=binary.name,
        private=binary.private,
        owner=binary.owner.username if binary.owner else None,
        created_at=binary.created_at.isoformat(),
        file=FileOut(sha256=file.sha256, md5=file.md5, sha1=file.sha1, size=file.size),
        analysis=AnalysisOut(
            machine=analysis.machine,
            arch=analysis.arch,
            magic=analysis.magic,
            timestamp=analysis.timestamp,
            characteristics=analysis.characteristics,
            linker_major=analysis.linker_major,
            linker_minor=analysis.linker_minor,
            entry_point=analysis.entry_point,
            image_base=analysis.image_base,
            section_alignment=analysis.section_alignment,
            file_alignment=analysis.file_alignment,
            subsystem=analysis.subsystem,
            dll_characteristics=analysis.dll_characteristics,
            size_of_image=analysis.size_of_image,
            section_count=analysis.section_count,
            directories=[
                DirectoryOut(index=d.index, name=d.name, va=d.va, size=d.size) for d in directories
            ],
            sections=[
                SectionOut(
                    index=s.index,
                    name=s.name,
                    virtual_size=s.virtual_size,
                    virtual_address=s.virtual_address,
                    raw_size=s.raw_size,
                    raw_offset=s.raw_offset,
                    characteristics=s.characteristics,
                    flags=decode_section_flags(s.characteristics),
                    entropy=s.entropy,
                )
                for s in sections
            ],
            imports=[
                ImportOut(dll=i.dll, name=i.name, ordinal=i.ordinal, hint=i.hint) for i in imports
            ],
            exports=[
                ExportOut(ordinal=e.ordinal, rva=e.rva, name=e.name, forwarder=e.forwarder) for e in exports
            ],
        ),
    )
