#!/usr/bin/env python3
"""Diagnostic script for T-flapping bug investigation."""
import re
import os

MODIFIED = "modified_clf/cmudict-07b.txt"
ORIGINAL = r"C:\Program Files\Synthesizer V Studio Basic\clf-data\cmudict-07b.txt"
PHONES = r"C:\Program Files\Synthesizer V Studio Basic\clf-data\english-arpabet-phones.txt"

def main():
    # Load valid phonemes
    valid = set()
    with open(PHONES, encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if parts:
                valid.add(parts[0])
    print(f"Valid phonemes: {len(valid)}")
    print(f"  {sorted(valid)}")
    print()

    # Read modified dict
    with open(MODIFIED, encoding="utf-8") as f:
        lines = f.readlines()

    total = len(lines)
    print(f"Modified dict: {total:,} lines")

    # Find original vs converted boundary
    last_stress = 0
    first_converted = None
    for i, l in enumerate(lines):
        s = l.strip()
        if not s or s.startswith(";;;"):
            continue
        parts = s.split()
        if len(parts) < 2:
            continue
        phonemes = parts[1:]
        has_stress = any(re.search(r"[0-9]$", p) for p in phonemes)
        if has_stress:
            last_stress = i + 1
        elif first_converted is None:
            first_converted = i + 1

    print(f"Original CMUdict entries end at line: {last_stress}")
    print(f"Our converted entries start at line: {first_converted}")
    print(f"Total original entries: ~{last_stress}")
    print(f"Total converted entries: ~{total - last_stress}")
    print()

    # Check if entries have valid phonemes
    bad_count = 0
    bad_examples = []
    for i, l in enumerate(lines):
        s = l.strip()
        if not s or s.startswith(";;;"):
            continue
        parts = s.split()
        if len(parts) < 2:
            continue
        word = parts[0]
        phonemes = parts[1:]
        for p in phonemes:
            if p not in valid:
                bad_count += 1
                if len(bad_examples) < 5:
                    bad_examples.append((i+1, word, " ".join(phonemes), p))
                break

    print(f"Entries with invalid phonemes: {bad_count}")
    for linenum, word, ph_str, bad in bad_examples:
        print(f"  Line {linenum}: {word} -> {ph_str} (bad: {bad!r})")
    print()

    # Check specific entries
    test_words = ["to", "the", "cat", "dog", "hello", "a", "i"]
    entries = {}
    with open(MODIFIED, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith(";;;"):
                continue
            parts = s.split(None, 1)
            if len(parts) == 2:
                entries[parts[0].lower()] = line.strip()

    print("Key English word entries:")
    for w in test_words:
        if w in entries:
            print(f"  {w}: {entries[w]}")
    print()

    # Check: is there a BOM?
    with open(MODIFIED, "rb") as f:
        first3 = f.read(3)
    print(f"Modified file BOM: {first3.hex()} ({first3})")
    has_bom = first3 == b"\xef\xbb\xbf"
    print(f"Has UTF-8 BOM: {has_bom}")
    if not has_bom:
        print("  WARNING: Original cmudict-07b.txt has BOM, modified does not!")
        print("  SynthV may read the file as ANSI/CP1252 without BOM.")
        print("  Hiragana entries would be garbled; ASCII entries would still work.")
    print()

    # File sizes
    orig_size = os.path.getsize(ORIGINAL)
    mod_size = os.path.getsize(MODIFIED)
    print(f"Original file: {orig_size:,} bytes")
    print(f"Modified file: {mod_size:,} bytes ({mod_size/orig_size:.1f}x larger)")
    print()

    # Check hiragana entry integrity
    hira_ok = 0
    hira_bad = 0
    for i, l in enumerate(lines):
        s = l.strip()
        if not s or s.startswith(";;;"):
            continue
        parts = s.split()
        if len(parts) < 2:
            continue
        word = parts[0]
        has_hira = any("\u3040" <= c <= "\u309f" for c in word)
        if has_hira:
            phonemes = parts[1:]
            if all(p in valid for p in phonemes):
                hira_ok += 1
            else:
                hira_bad += 1
                if hira_bad <= 3:
                    bad_p = [p for p in phonemes if p not in valid][0]
                    print(f"  Bad hiragana entry line {i+1}: {word} -> {' '.join(phonemes)} (bad: {bad_p!r})")

    print(f"Hiragana entries valid: {hira_ok}")
    print(f"Hiragana entries INVALID: {hira_bad}")

if __name__ == "__main__":
    main()
