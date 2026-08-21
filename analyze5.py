import re

EXE_PATH = r"C:\Program Files\Synthesizer V Studio Basic\synthv-studio.exe"

with open(EXE_PATH, "rb") as f:
    data = f.read()

# The binary is a PE32+ - parse the export table
pe_offset = int.from_bytes(data[0x3c:0x40], 'little')
opt_hdr = pe_offset + 24

# Parse optional header magic to find data directories
magic = int.from_bytes(data[opt_hdr:opt_hdr+2], 'little')
if magic == 0x20b:  # PE32+
    num_rva_sizes = int.from_bytes(data[opt_hdr+108:opt_hdr+112], 'little')
    data_dir_start = opt_hdr + 112
else:
    num_rva_sizes = int.from_bytes(data[opt_hdr+92:opt_hdr+96], 'little')
    data_dir_start = opt_hdr + 96

print(f"PE magic: {magic:#x}, Number of data directories: {num_rva_sizes}")

# Read data directories
dirs = []
for i in range(min(num_rva_sizes, 16)):
    rva = int.from_bytes(data[data_dir_start + i*8 : data_dir_start + i*8 + 4], 'little')
    sz = int.from_bytes(data[data_dir_start + i*8 + 4 : data_dir_start + i*8 + 8], 'little')
    dirs.append((rva, sz))

dir_names = ['Export', 'Import', 'Resource', 'Exception', 'Security',
             'BaseReloc', 'Debug', 'Architecture', 'GlobalPtr', 'TLS',
             'LoadConfig', 'BoundImport', 'IAT', 'DelayImport',
             'ComDescriptor', 'Reserved']

print("\n=== DATA DIRECTORIES ===")
for i, (rva, sz) in enumerate(dirs):
    if sz > 0:
        name = dir_names[i] if i < len(dir_names) else f"#{i}"
        print(f"  [{i:2d}] {name:16s} RVA={rva:#010x} Size={sz:#x}")

# Parse sections
num_sections = int.from_bytes(data[pe_offset+6:pe_offset+8], 'little')
opt_header_size = int.from_bytes(data[pe_offset+20:pe_offset+22], 'little')
section_start = pe_offset + 24 + opt_header_size

sections = []
print(f"\n=== SECTIONS ({num_sections}) ===")
for i in range(num_sections):
    s = section_start + i * 40
    name = data[s:s+8].rstrip(b'\x00').decode('ascii', errors='ignore')
    vsize = int.from_bytes(data[s+8:s+12], 'little')
    vaddr = int.from_bytes(data[s+12:s+16], 'little')
    rawsize = int.from_bytes(data[s+16:s+20], 'little')
    rawptr = int.from_bytes(data[s+20:s+24], 'little')
    sections.append((name, vaddr, vsize, rawptr, rawsize))
    print(f"  {name:8s} VA={vaddr:#010x} VSize={vsize:#x} Raw={rawptr:#010x} RawSize={rawsize:#x}")

# Look for strings in .rdata (read-only data) section
print("\n=== NOTABLE ASCII STRINGS ===")
strings = re.findall(rb'[\x20-\x7e]{8,}', data)
notable = set()
for s in strings:
    decoded = s.decode('ascii', errors='ignore')
    dl = decoded.lower()
    if any(kw in dl for kw in [
        'phoneme', 'lyric', 'phonetic', 'arpabet', 'dict', 'lookup',
        'note_on', 'note_off', 'pitch_bend',
        'text_to_', 'to_phoneme', 'phonemize',
        'voicebank', 'singer', 'vsinger',
        'Japanese', 'Chinese', 'english',
        'error:', 'warning:', 'cannot', 'failed',
        'json', '.json', 'database',
        'svbasic', 'synthv', 'dreamtonics',
    ]):
        if decoded not in notable:
            notable.add(decoded)
            # Find offset
            idx = data.find(s)
            print(f"  @{idx:#010x}: {decoded[:100]}")

# Find the export table if present
if dirs[0][0] > 0 and dirs[0][1] > 0:
    print("\n=== EXPORT TABLE ===")
    exp_rva = dirs[0][0]
    exp_sz = dirs[0][1]
    for name, va, vs, rp, rs in sections:
        if va <= exp_rva < va + vs:
            offset = exp_rva - va + rp
            num_funcs = int.from_bytes(data[offset+20:offset+24], 'little')
            num_names = int.from_bytes(data[offset+24:offset+28], 'little')
            addr_funcs = int.from_bytes(data[offset+28:offset+32], 'little')
            addr_names = int.from_bytes(data[offset+32:offset+36], 'little')
            addr_ords = int.from_bytes(data[offset+36:offset+40], 'little')
            dll_name_rva = int.from_bytes(data[offset+12:offset+16], 'little')
            
            if dll_name_rva:
                dn_off = dll_name_rva - va + rp
                dn_end = data.index(b'\x00', dn_off)
                print(f"  DLL: {data[dn_off:dn_end].decode()}")
            
            print(f"  Functions: {num_funcs}, Names: {num_names}")
            
            # List named exports
            for i in range(min(num_names, 50)):
                name_rva_ptr = addr_names - va + rp + i * 4
                name_rva_val = int.from_bytes(data[name_rva_ptr:name_rva_ptr+4], 'little')
                name_off = name_rva_val - va + rp
                name_end = data.index(b'\x00', name_off)
                func_name = data[name_off:name_end].decode('ascii', errors='ignore')
                
                ord_ptr = addr_ords - va + rp + i * 2
                ordinal = int.from_bytes(data[ord_ptr:ord_ptr+2], 'little')
                func_ptr = addr_funcs - va + rp + ordinal * 4
                func_rva = int.from_bytes(data[func_ptr:func_ptr+4], 'little')
                
                print(f"  @{func_rva:#010x} ordinal={ordinal} {func_name}")
            break
