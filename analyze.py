import re
import struct
import sys

EXE_PATH = r"C:\Program Files\Synthesizer V Studio Basic\synthv-studio.exe"

with open(EXE_PATH, "rb") as f:
    data = f.read()

print(f"Binary size: {len(data)} bytes")

# Search ASCII strings
ascii_strings = re.findall(b'[\x20-\x7e]{6,}', data)
keywords = ['phonem', 'voicebank', 'dictionar', 'lookup', 'resolve', 'diphth', 
            'conson', 'vowel', 'accent', 'lyric', 'symbol', 'arpabet', 'singer',
            'tuning', 'render', 'sample', 'plugin', 'script', 'label', 'Hanzi',
            'pinyin', 'romaji', 'kana', 'C consonant', 'V vowel']

print("\n=== KEYWORD MATCHES ===")
seen = set()
for s in ascii_strings:
    decoded = s.decode('ascii', errors='ignore')
    for kw in keywords:
        if kw.lower() in decoded.lower() and decoded not in seen:
            seen.add(decoded)
            context_start = max(0, decoded.lower().find(kw.lower()) - 30)
            context_end = min(len(decoded), decoded.lower().find(kw.lower()) + len(kw) + 40)
            print(f'  [{kw}] ...{decoded[context_start:context_end]}...')
            break

# Search UTF-16LE strings (Windows wide strings)
utf16_strings = re.findall(b'(?:[\x20-\x7e]\x00){6,}', data)
print(f"\n=== UTF-16 STRINGS ({len(utf16_strings)} found, showing matches) ===")
seen_utf16 = set()
for s in utf16_strings:
    try:
        decoded = s.decode('utf-16-le', errors='ignore')
        for kw in keywords:
            if kw.lower() in decoded.lower() and decoded not in seen_utf16:
                seen_utf16.add(decoded)
                print(f'  [{kw}] {decoded}')
                break
    except:
        pass

# Look for .svp file references
print("\n=== FILE EXTENSION REFERENCES ===")
exts = [b'.svp', b'.vvd', b'.dsj', b'.dtm', b'.s5p', b'.vsdx', b'.drag']
for ext in exts:
    positions = []
    pos = 0
    while True:
        pos = data.find(ext, pos)
        if pos == -1:
            break
        # Get context around the match
        start = max(0, pos - 20)
        end = min(len(data), pos + len(ext) + 20)
        context = data[start:end]
        printable = ''.join(chr(b) if 32 <= b < 127 else '.' for b in context)
        positions.append((pos, printable))
        pos += 1
    if positions:
        print(f"  {ext.decode()}: {len(positions)} occurrences")
        for p, ctx in positions[:3]:
            print(f"    @{p:#x}: {ctx}")
