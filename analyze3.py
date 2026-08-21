import re

EXE_PATH = r"C:\Program Files\Synthesizer V Studio Basic\synthv-studio.exe"

with open(EXE_PATH, "rb") as f:
    data = f.read()

# Look for mangled C++ symbol names (they contain class/function names)
mangled = re.findall(b'(\??[_A-Za-z@?][\x21-\x7e]{8,200})', data)
keywords = ['phonem', 'voice', 'sing', 'note', 'lyric', 'pitch', 'tune',
            'render', 'audio', 'sample', 'dict', 'symbol', 'lang',
            'accent', 'tone', 'prosod', 'vowel', 'conson']

print("=== MANGLED C++ SYMBOLS (phoneme-related) ===")
seen = set()
for m in mangled:
    s = m.decode('ascii', errors='ignore')
    for kw in keywords:
        if kw in s.lower() and s not in seen:
            seen.add(s)
            print(f"  {s[:120]}")
            break

# Also search for Qt signal/slot strings
print("\n=== Qt SIGNAL/SLOT PATTERNS ===")
qt_patterns = re.findall(b'(2qed\w+|2Qpinyin|2Qphonem|2Qvoice|2Qsing|2Qnote|2Qlyric|2Qtune|2Qrender)', data)
for p in qt_patterns[:20]:
    print(f"  {p.decode('ascii', errors='ignore')}")

# Search for all strings containing 'synth' or 'dream'
print("\n=== SYNTH/DREAM STRINGS ===")
for m in re.finditer(b'([Ss]ynth[a-zA-Z0-9_. -]{2,60}|[Dd]ream[a-zA-Z0-9_. -]{2,60})', data):
    s = m.decode('ascii', errors='ignore')
    if s not in seen:
        seen.add(s)
        print(f"  @{m.start():#010x}: {s}")

# Check if binary is packed
print("\n=== SECTION INFO ===")
pe_offset = int.from_bytes(data[0x3c:0x40], 'little')
num_sections = int.from_bytes(data[pe_offset+6:pe_offset+8], 'little')
opt_header_size = int.from_bytes(data[pe_offset+20:pe_offset+22], 'little')
section_start = pe_offset + 24 + opt_header_size
for i in range(num_sections):
    s = section_start + i * 40
    name = data[s:s+8].rstrip(b'\x00').decode('ascii', errors='ignore')
    vsize = int.from_bytes(data[s+8:s+12], 'little')
    rawsize = int.from_bytes(data[s+16:s+20], 'little')
    print(f"  Section '{name}': VirtualSize={vsize:#x} RawSize={rawsize:#x}")
