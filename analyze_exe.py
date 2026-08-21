import re

EXE_PATH = r"C:\Program Files\Synthesizer V Studio Basic\synthv-studio.exe"

with open(EXE_PATH, "rb") as f:
    data = f.read()

print(f"Binary size: {len(data)} bytes")

# Search for phoneme-related strings
keywords = [
    b'arpabet', b'ARPAbet', b'phoneme', b'Phoneme', b'PHONEME',
    b'phonetic', b'Phonetic', b'japanese', b'Japanese', b'JAPANESE',
    b'language', b'Language', b'dictionary', b'Dictionary',
    b'pronounc', b'Pronounc', b'lyrics', b'Lyrics',
    b'bet-phones', b'romaji', b'Romaji',
    b'phonemiz', b'Phonemiz',
    b'note_', b'Note_',
    b'singer', b'Singer', b'SINGER',
    b'voice_', b'Voice_',
    b'synthv', b'SynthV', b'SYNTHV',
    b'vsdb', b'VSDB',
    b'getNote', b'setNote', b'getLyric', b'setLyric',
    b'phoneme_type', b'PhonemeType',
    b'phonemeGroup', b'PhonemeGroup',
    b'measure_', b'tick_',
    b'vowel', b'Vowel', b'consonant', b'Consonant',
    b'blank', b'Blank', b'pau', b'sil',
    b'allophone', b'Allophone',
    b'resource', b'Resource',
]

print("\n=== PHONEME-RELATED STRINGS IN BINARY ===")
found = set()
for kw in keywords:
    idx = 0
    while True:
        pos = data.find(kw, idx)
        if pos == -1:
            break
        # Extract surrounding context
        start = max(0, pos - 8)
        end = min(len(data), pos + len(kw) + 40)
        context = data[start:end]
        # Make it printable
        printable = ''.join(chr(b) if 32 <= b < 127 else '.' for b in context)
        key = (pos, kw.decode('ascii', errors='ignore'))
        if key not in found:
            found.add(key)
            print(f"  @{pos:#08x}: {printable}")
        idx = pos + 1

# Also search for file path patterns
print("\n=== FILE PATH PATTERNS ===")
path_patterns = [
    rb'[A-Za-z]:\\[^\x00]{5,80}',
    rb'voice\.[0-9]+',
    rb'\.nofs',
    rb'\.svp',
    rb'\.svpp',
    rb'dicts[/\\]',
    rb'databases[/\\]',
]

for pat in path_patterns:
    for m in re.finditer(pat, data):
        s = m.group().decode('ascii', errors='ignore')
        pos = m.start()
        print(f"  @{pos:#08x}: {s}")
