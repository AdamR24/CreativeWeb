import hashlib
import math
import struct

MACHINE_I386 = 0x14C
MACHINE_AMD64 = 0x8664
ARCH_NAMES = {MACHINE_I386: "x86", MACHINE_AMD64: "x64"}
PE32_MAGIC = 0x10B
PE32PLUS_MAGIC = 0x20B

SECTION_FLAGS = [
    (0x00000020, "CODE"),
    (0x00000040, "INITIALIZED_DATA"),
    (0x00000080, "UNINITIALIZED_DATA"),
    (0x02000000, "DISCARDABLE"),
    (0x04000000, "NOT_CACHED"),
    (0x08000000, "NOT_PAGED"),
    (0x10000000, "SHARED"),
    (0x20000000, "EXECUTE"),
    (0x40000000, "READ"),
    (0x80000000, "WRITE"),
]

DIRECTORY_NAMES = [
    "EXPORT_TABLE", "IMPORT_TABLE", "RESOURCE_TABLE", "EXCEPTION_TABLE",
    "SECURITY_TABLE", "BASERELOC_TABLE", "DEBUG", "ARCHITECTURE",
    "GLOBAL_PTR", "TLS_TABLE", "LOAD_CONFIG", "BOUND_IMPORT",
    "IAT", "DELAY_IMPORT", "COM_DESCRIPTOR", "RESERVED",
]
MAX_DIRECTORIES = 16


class PEError(Exception):
    pass


def decode_section_flags(characteristics):
    return [label for bit, label in SECTION_FLAGS if characteristics & bit]


def _entropy(data, offset, size):
    blob = data[offset:offset + size]
    if not blob:
        return 0.0
    total = len(blob)
    entropy = 0.0
    for value in range(256):
        count = blob.count(value)
        if count:
            p = count / total
            entropy -= p * math.log2(p)
    return entropy


def _rva_to_offset(rva, sections):
    for s in sections:
        span = s["virtual_size"] or s["raw_size"]
        if s["virtual_address"] <= rva < s["virtual_address"] + span:
            return s["raw_offset"] + (rva - s["virtual_address"])
    return None


def _cstr(data, offset, limit=255):
    if offset is None or offset < 0 or offset >= len(data):
        raise PEError("String offset out of bounds.")
    end = data.find(b"\x00", offset, offset + limit)
    if end == -1:
        end = offset + limit
    return data[offset:end].decode("ascii", "replace")


def _parse_imports(data, sections, directories, plus):
    results = []
    try:
        table = directories[1] if len(directories) > 1 else None
        if table is None or table["size"] == 0:
            return results
        desc_off = _rva_to_offset(table["va"], sections)
        if desc_off is None:
            return results
        thunk_width = 8 if plus else 4
        thunk_flag = 0x8000000000000000 if plus else 0x80000000
        for _ in range(256):
            oft, _, _, name_rva, ft = struct.unpack_from("<IIIII", data, desc_off)
            if oft == 0 and ft == 0 and name_rva == 0:
                break
            dll = _cstr(data, _rva_to_offset(name_rva, sections))
            thunk_off = _rva_to_offset(oft or ft, sections)
            while thunk_off is not None:
                value = struct.unpack_from("<Q" if plus else "<I", data, thunk_off)[0]
                if value == 0:
                    break
                if value & thunk_flag:
                    results.append({"dll": dll, "name": None, "ordinal": value & 0xFFFF, "hint": None})
                else:
                    entry_off = _rva_to_offset(value, sections)
                    if entry_off is None:
                        break
                    hint = struct.unpack_from("<H", data, entry_off)[0]
                    results.append({"dll": dll, "name": _cstr(data, entry_off + 2), "ordinal": None, "hint": hint})
                thunk_off += thunk_width
            desc_off += 20
    except (PEError, struct.error):
        pass
    return results


def _parse_exports(data, sections, directories):
    try:
        table = directories[0] if directories else None
        if table is None or table["size"] == 0:
            return []
        dir_off = _rva_to_offset(table["va"], sections)
        if dir_off is None:
            return []
        (_, _, _, _, _, base, n_funcs, n_names, funcs_rva, names_rva,
         ords_rva) = struct.unpack_from("<IIHHIIIIIII", data, dir_off)
        dir_section = None
        for s in sections:
            span = s["virtual_size"] or s["raw_size"]
            if s["virtual_address"] <= table["va"] < s["virtual_address"] + span:
                dir_section = s
                break

        funcs_off = _rva_to_offset(funcs_rva, sections)
        if funcs_off is None:
            raise PEError("Export functions array unmapped.")
        func_rvas = [struct.unpack_from("<I", data, funcs_off + i * 4)[0] for i in range(min(n_funcs, 65536))]

        names_by_index = {}
        names_off = _rva_to_offset(names_rva, sections)
        ords_off = _rva_to_offset(ords_rva, sections)
        if names_off is not None and ords_off is not None:
            for j in range(min(n_names, 65536)):
                name_ptr = struct.unpack_from("<I", data, names_off + j * 4)[0]
                func_index = struct.unpack_from("<H", data, ords_off + j * 2)[0]
                names_by_index[func_index] = _cstr(data, _rva_to_offset(name_ptr, sections))

        results = []
        for i, rva in enumerate(func_rvas):
            forwarder = None
            if dir_section is not None:
                span = dir_section["virtual_size"] or dir_section["raw_size"]
                if dir_section["virtual_address"] <= rva < dir_section["virtual_address"] + span:
                    forwarder = _cstr(data, _rva_to_offset(rva, sections))
            results.append({
                "ordinal": base + i,
                "rva": rva,
                "name": names_by_index.get(i),
                "forwarder": forwarder,
            })
        return results
    except (PEError, struct.error):
        return []


def parse(data):
    if len(data) < 64:
        raise PEError("File is too small to be a PE binary.")
    if data[0:2] != b"MZ":
        raise PEError("Missing MZ signature, not a PE binary.")

    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if e_lfanew < 0x40 or e_lfanew + 24 > len(data):
        raise PEError("Invalid PE header offset.")
    if data[e_lfanew:e_lfanew + 4] != b"PE\x00\x00":
        raise PEError("Invalid PE signature, corrupt or not a PE binary.")

    (machine, section_count, timestamp, _, _, opt_size,
     characteristics) = struct.unpack_from("<HHIIIHH", data, e_lfanew + 4)
    if machine not in ARCH_NAMES:
        raise PEError("Unsupported machine type 0x%04X, only x64 and x86 are supported." % machine)
    if section_count > 96:
        raise PEError("Unreasonable section count.")

    opt_off = e_lfanew + 24
    if opt_off + opt_size > len(data):
        raise PEError("Optional header extends past end of file.")

    magic = struct.unpack_from("<H", data, opt_off)[0]
    if magic == PE32PLUS_MAGIC:
        plus = True
    elif magic == PE32_MAGIC:
        plus = False
    else:
        raise PEError("Unknown optional header magic 0x%04X." % magic)

    linker_major, linker_minor = struct.unpack_from("<BB", data, opt_off + 2)
    entry_point = struct.unpack_from("<I", data, opt_off + 16)[0]
    image_base = struct.unpack_from("<Q" if plus else "<I", data, opt_off + (24 if plus else 28))[0]
    section_alignment, file_alignment = struct.unpack_from("<II", data, opt_off + 32)
    size_of_image = struct.unpack_from("<I", data, opt_off + 56)[0]
    subsystem, dll_characteristics = struct.unpack_from("<HH", data, opt_off + 68)

    n_rva = struct.unpack_from("<I", data, opt_off + (108 if plus else 92))[0]
    dir_base = opt_off + (112 if plus else 96)
    dir_count = min(n_rva, MAX_DIRECTORIES)
    if dir_base + dir_count * 8 > len(data):
        raise PEError("Data directories extend past end of file.")
    directories = []
    for i in range(dir_count):
        va, size = struct.unpack_from("<II", data, dir_base + i * 8)
        directories.append({"index": i, "name": DIRECTORY_NAMES[i], "va": va, "size": size})

    table_off = opt_off + opt_size
    if table_off + section_count * 40 > len(data):
        raise PEError("Section table extends past end of file.")

    sections = []
    for i in range(section_count):
        (raw_name, vsize, va, raw_size, raw_ptr, _, _, _, _,
         chars) = struct.unpack_from("<8sIIIIIIHHI", data, table_off + i * 40)
        sections.append({
            "index": i,
            "name": raw_name.rstrip(b"\x00").decode("ascii", "replace"),
            "virtual_size": vsize,
            "virtual_address": va,
            "raw_size": raw_size,
            "raw_offset": raw_ptr,
            "characteristics": chars,
            "flags": decode_section_flags(chars),
            "entropy": _entropy(data, raw_ptr, raw_size),
        })

    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "sha1": hashlib.sha1(data).hexdigest(),
        "md5": hashlib.md5(data).hexdigest(),
        "size": len(data),
        "machine": machine,
        "arch": ARCH_NAMES[machine],
        "magic": "PE32+" if plus else "PE32",
        "timestamp": timestamp,
        "characteristics": characteristics,
        "linker_major": linker_major,
        "linker_minor": linker_minor,
        "entry_point": entry_point,
        "image_base": image_base,
        "section_alignment": section_alignment,
        "file_alignment": file_alignment,
        "subsystem": subsystem,
        "dll_characteristics": dll_characteristics,
        "size_of_image": size_of_image,
        "section_count": section_count,
        "directories": directories,
        "sections": sections,
        "imports": _parse_imports(data, sections, directories, plus),
        "exports": _parse_exports(data, sections, directories),
    }
