import re
import sys

EXE_PATH = r"C:\Program Files\Synthesizer V Studio Basic\synthv-studio.exe"

with open(EXE_PATH, "rb") as f:
    data = f.read()

print(f"Binary size: {len(data)} bytes")

# Search UTF-16LE strings (wide strings used by Qt/Windows APIs)
# These are much more common in Qt apps
utf16_strings = []
for m in re.finditer(b'((?:[\x20-\x7e]\x00){4,})', data):
    try:
        decoded = m.group(1).decode('utf-16-le', errors='ignore')
        utf16_strings.append((m.start(), decoded))
    except:
        pass

print(f"Found {len(utf16_strings)} UTF-16 strings")

# Search for phoneme-related keywords in UTF-16 strings
keywords = [
    'phonem', 'voicebank', 'dictionar', 'lookup', 'resolve',
    'diphth', 'conson', 'vowel', 'accent', 'lyric', 'symbol',
    'arpabet', 'singer', 'tuning', 'render', 'sample', 'plugin',
    'script', 'label', 'Hanzi', 'pinyin', 'romaji', 'kana',
    'language', 'portrait', 'voice', 'pronounc', 'phonetic',
    'frequency', 'pitch', 'note', 'syllable', 'segment',
    'transition', 'blend', 'crossfade', 'overlap',
    'string', 'map', 'table', 'dict', 'index',
    'utf8', 'utf16', 'encode', 'decode',
    'bravura', 'smufl', 'musicxml',
    'phoneme_map', 'phoneme_set', 'phoneme_list',
    'sing', 'song', 'track', 'measure', 'beat',
    'tempo', 'time_sig', 'key_sig',
    'a b c d e f g h i j k l m n o p q r s t u v w x y z',
    'aa ae ah ao aw ax ay',
    'b ch d dh f g hh ih',
    'jh k l m n ng ow',
    'p r s sh t th uh',
    'uw v w y z zh',
]

print("\n=== UTF-16 STRING MATCHES ===")
seen = set()
for pos, s in utf16_strings:
    sl = s.lower()
    for kw in keywords:
        if kw.lower() in sl and s not in seen:
            seen.add(s)
            idx = sl.find(kw.lower())
            ctx_start = max(0, idx - 30)
            ctx_end = min(len(s), idx + len(kw) + 40)
            print(f'  @{pos:#010x} [{kw}] ...{s[ctx_start:ctx_end]}...')
            break

# Also search for common SynthV internal patterns
print("\n=== DIRECTORY/PATH REFERENCES ===")
path_patterns = [b'voice', b'voicebank', b'Dreamtonics', b'Synthesizer']
for pat in path_patterns:
    # UTF-16 search
    utf16_pat = pat + b'\x00'
    pos = 0
    count = 0
    while count < 5:
        pos = data.find(utf16_pat, pos)
        if pos == -1:
            break
        end = pos + min(200, len(data) - pos)
        chunk = data[pos:end]
        # Decode until null
        decoded = chunk.decode('utf-16-le', errors='ignore').split('\x00')[0]
        if len(decoded) > 3:
            print(f'  @{pos:#010x}: {decoded[:100]}')
        pos += len(utf16_pat)
        count += 1

# Search for phoneme name strings (single-char phoneme names used in SynthV)
print("\n=== PHONEME NAME PATTERNS ===")
# SynthV uses ARPAbet-style phonemes like: aa, ae, ah, ao, aw, ax, ay, b, ch, d, dh, etc.
# Look for sequences of these
arpabet = ['aa', 'ae', 'ah', 'ao', 'aw', 'ax', 'ay', 'b', 'ch', 'd', 'dh', 'eh', 'er', 'ey', 
           'f', 'g', 'hh', 'ih', 'iy', 'jh', 'k', 'l', 'm', 'n', 'ng', 'ow', 'oy', 'p', 'r',
           's', 'sh', 't', 'th', 'uh', 'uw', 'v', 'w', 'y', 'z', 'zh']

# Search for these as UTF-16 strings in arrays/sequences
for i, ph in enumerate(arpabet[:5]):
    pattern = ph.encode('ascii')
    utf16_pattern = b''.join(c + b'\x00' for c in pattern)
    pos = 0
    found = 0
    while found < 3:
        pos = data.find(utf16_pattern, pos)
        if pos == -1:
            break
        # Check if it's part of a larger phoneme list
        context_start = max(0, pos - 40)
        context_end = min(len(data), pos + len(utf16_pattern) + 40)
        ctx = data[context_start:context_end]
        decoded_ctx = ctx.decode('utf-16-le', errors='ignore')
        print(f'  UTF-16 "{ph}" @{pos:#010x}: ...{decoded_ctx}...')
        pos += 1
        found += 1
