import re

EXE_PATH = r"C:\Program Files\Synthesizer V Studio Basic\synthv-studio.exe"

with open(EXE_PATH, "rb") as f:
    data = f.read()

# PE header parsing
pe_offset = int.from_bytes(data[0x3c:0x40], 'little')

# Import table
print("=== IMPORT TABLE (DLLs imported) ===")
opt_hdr = pe_offset + 24
data_dir_import = opt_hdr + 128  # 13th entry (index 12) = Import Table
import_rva = int.from_bytes(data[data_dir_import:data_dir_import+4], 'little')
import_size = int.from_bytes(data[data_dir_import+4:data_dir_import+8], 'little')

if import_rva:
    # Find which section contains import_rva
    num_sections = int.from_bytes(data[pe_offset+6:pe_offset+8], 'little')
    opt_header_size = int.from_bytes(data[pe_offset+20:pe_offset+22], 'little')
    section_start = pe_offset + 24 + opt_header_size
    
    for i in range(num_sections):
        s = section_start + i * 40
        name = data[s:s+8].rstrip(b'\x00').decode('ascii', errors='ignore')
        vaddr = int.from_bytes(data[s+12:s+16], 'little')
        vsize = int.from_bytes(data[s+8:s+12], 'little')
        raw_ptr = int.from_bytes(data[s+20:s+24], 'little')
        
        if vaddr <= import_rva < vaddr + vsize:
            offset_in_section = import_rva - vaddr + raw_ptr
            dll_names = []
            pos = offset_in_section
            while pos < offset_in_section + import_size:
                ilt_rva = int.from_bytes(data[pos:pos+4], 'little')
                if ilt_rva == 0:
                    break
                name_rva = int.from_bytes(data[pos+12:pos+16], 'little')
                if name_rva:
                    name_off = name_rva - vaddr + raw_ptr
                    end = data.index(b'\x00', name_off)
                    dll_name = data[name_off:end].decode('ascii', errors='ignore')
                    dll_names.append(dll_name)
                    print(f"  {dll_name}")
                pos += 20
            break

# Search for known Dreamtonics/SynthV internal class names
print("\n=== MANGLED SYMBOLS WITH 'phon' or 'voice' or 'sing' ===")
symbols = re.findall(rb'[\?\@][\?\@_A-Za-z0-9@]{4,200}', data)
for sym in symbols:
    s = sym.decode('ascii', errors='ignore').lower()
    if any(kw in s for kw in ['phon', 'voice', 'sing', 'lyric', 'tune', 'render', 'accent']):
        # Demangle roughly
        print(f"  {sym.decode('ascii', errors='ignore')[:150]}")

# Look for string "not found" type error messages that might reference phoneme lookups
print("\n=== ERROR/INFO MESSAGE STRINGS (ASCII) ===")
msgs = re.findall(rb'([\x20-\x7e]{10,200})', data)
seen = set()
for m in msgs:
    s = m.decode('ascii', errors='ignore')
    sl = s.lower()
    if any(kw in sl for kw in ['not found', 'cannot find', 'failed to', 'error', 'invalid', 'unknown', 'unsupported']):
        if s not in seen and 'asmjit' not in sl and 'Qt' not in s:
            seen.add(s)
            print(f"  {s[:120]}")
            if len(seen) > 40:
                break
