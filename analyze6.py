import struct

# Analyze the voicebank binary to find phoneme tables
VB_PATH = r"C:\Users\jamie\OneDrive\Documents\Dreamtonics\Synthesizer V Studio\databases\Kasane_Teto_(Lite)\voice.100.nofs"

with open(VB_PATH, "rb") as f:
    data = f.read()

print(f"Voicebank size: {len(data)} bytes")

# Search for common ARPAbet phoneme names as ASCII
import re
arpabet = ['aa', 'ae', 'ah', 'ao', 'aw', 'ax', 'ay', 'b', 'ch', 'd', 'dh', 'eh', 'er', 'ey',
           'f', 'g', 'hh', 'ih', 'iy', 'jh', 'k', 'l', 'm', 'n', 'ng', 'ow', 'oy', 'p', 'r',
           's', 'sh', 't', 'th', 'uh', 'uw', 'v', 'w', 'y', 'z', 'zh']

# Search for Japanese phonemes in various encodings
jp_phonemes = ['a', 'i', 'u', 'e', 'o', 'ka', 'ki', 'ku', 'ke', 'ko', 
               'sa', 'si', 'su', 'se', 'so', 'ta', 'ti', 'tu', 'te', 'to',
               'na', 'ni', 'nu', 'ne', 'no', 'ha', 'hi', 'hu', 'he', 'ho',
               'ma', 'mi', 'mu', 'me', 'mo', 'ya', 'yu', 'yo', 'ra', 'ri',
               'ru', 're', 'ro', 'wa', 'wo', 'n', 'ga', 'gi', 'gu', 'ge', 'go',
               'za', 'zi', 'zu', 'ze', 'zo', 'da', 'di', 'du', 'de', 'do',
               'ba', 'bi', 'bu', 'be', 'bo', 'pa', 'pi', 'pu', 'pe', 'po']

# Check first 4KB for headers
print("\n=== HEADER (first 256 bytes) ===")
header = data[:256]
print(header[:128].hex(' '))
print()

# Look for ASCII phoneme name sequences
print("=== SEARCHING FOR PHONEME SEQUENCES IN ASCII ===")
ascii_data = data
for ph in arpabet[:10]:
    # Search for the phoneme name as plain ASCII
    idx = 0
    found = 0
    while found < 3:
        pos = ascii_data.find(ph.encode('ascii'), idx)
        if pos == -1:
            break
        # Get context
        ctx_start = max(0, pos - 10)
        ctx_end = min(len(ascii_data), pos + len(ph) + 30)
        ctx = ascii_data[ctx_start:ctx_end]
        printable = ''.join(chr(b) if 32 <= b < 127 else '.' for b in ctx)
        print(f'  ASCII "{ph}" @{pos:#010x}: {printable}')
        idx = pos + 1
        found += 1

# Search for UTF-16LE phoneme names
print("\n=== SEARCHING FOR PHONEME SEQUENCES IN UTF-16LE ===")
for ph in arpabet[:10]:
    pattern = ph.encode('ascii')
    utf16 = b''.join([bytes([b, 0]) for b in pattern])
    idx = 0
    found = 0
    while found < 3:
        pos = ascii_data.find(utf16, idx)
        if pos == -1:
            break
        ctx_start = max(0, pos - 20)
        ctx_end = min(len(ascii_data), pos + len(utf16) + 40)
        ctx = ascii_data[ctx_start:ctx_end]
        decoded = ctx.decode('utf-16-le', errors='replace')
        print(f'  UTF16 "{ph}" @{pos:#010x}: {decoded}')
        idx = pos + 2
        found += 1

# Look for "C V" patterns (consonant-vowel pairs typical of Japanese)
print("\n=== SEARCHING FOR CV PAIR SEQUENCES (Japanese) ===")
cv_pairs = [b'ka', b'ki', b'ku', b'ke', b'ko', b'sa', b'si', b'su', b'se', b'so',
            b'ta', b'ti', b'tu', b'te', b'to', b'na', b'ni', b'nu', b'ne', b'no',
            b'ha', b'hi', b'hu', b'he', b'ho', b'ma', b'mi', b'mu', b'me', b'mo',
            b'ra', b'ri', b'ru', b're', b'ro', b'ya', b'yu', b'yo', b'wa', b'wo']

for cv in cv_pairs[:5]:
    idx = 0
    found = 0
    while found < 3:
        pos = ascii_data.find(cv, idx)
        if pos == -1:
            break
        ctx_start = max(0, pos - 10)
        ctx_end = min(len(ascii_data), pos + len(cv) + 30)
        ctx = ascii_data[ctx_start:ctx_end]
        printable = ''.join(chr(b) if 32 <= b < 127 else '.' for b in ctx)
        print(f'  CV "{cv.decode()}" @{pos:#010x}: {printable}')
        idx = pos + 1
        found += 1

# Also analyze the smallest svp file
print("\n=== SVP FILE ANALYSIS ===")
SVP_PATH = r"C:\Users\jamie\OneDrive\Documents\Dreamtonics\Synthesizer V Studio\recovery\29_Jul_2026_db988771.svp"
with open(SVP_PATH, "rb") as f:
    svp = f.read()

# Check if it's protobuf or JSON
print(f"SVP size: {len(svp)} bytes")
print(f"First 100 bytes hex: {svp[:100].hex(' ')}")
print(f"First 100 bytes ASCII: {''.join(chr(b) if 32 <= b < 127 else '.' for b in svp[:100])}")

# Search for phoneme strings in svp
for ph in ['d', 'ao', 'n', 't', 'ih']:
    pos = svp.find(ph.encode('ascii'))
    if pos != -1:
        ctx = svp[max(0,pos-20):pos+len(ph)+20]
        print(f'  SVP phoneme "{ph}" @{pos:#010x}: {"".join(chr(b) if 32<=b<127 else "." for b in ctx)}')
