#!/usr/bin/env python3
"""
SynthV multi-language dictionary generator.

Generates expanded target-language dictionaries that include source-language
words mapped to target-language phonemes, using IPA as intermediate.
Multiple source languages can be merged into one target dictionary:

Usage:
  python generate_dict.py --source english --target japanese
  python generate_dict.py --source japanese,mandarin,spanish --target english
  python generate_dict.py --source japanese --source mandarin --target english
  python generate_dict.py --list

Requires: espeak-ng (for text-to-IPA conversion)
Install: pip install espeak-ng  OR  pacman -S espeak-ng  OR  choco install espeak-ng
"""

import argparse
import os
import re
import subprocess
import sys

try:
    from synthv_languages import SYNTHV_LANGUAGES, ipa_to_target_phoneme, _clean_espeak_ipa, arpabet_to_target, SOURCE_TO_TARGET, _JAPANESE_TO_ENGLISH
except ImportError:
    print("ERROR: synthv_languages.py not found in same directory.")
    sys.exit(1)

CLF_DIR = r"C:\Program Files\Synthesizer V Studio Basic\clf-data"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modified_clf")

# ── Source language dictionaries ─────────────────────────────────────

def read_cmudict():
    """Read CMUdict for English. Returns dict: word -> ARPAbet phoneme list."""
    path = os.path.join(CLF_DIR, "cmudict-07b.txt")
    if not os.path.exists(path):
        print(f"  WARNING: {path} not found")
        return {}
    entries = {}
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(";;;"):
                continue
            parts = re.split(r'  +', line, maxsplit=1)
            if len(parts) != 2:
                continue
            word = parts[0].lower().strip()
            if not word or not word[0].isalpha():
                continue
            if "(" in word:
                continue
            tokens = parts[1].split()
            phonemes = [t.rstrip("012") for t in tokens]
            entries[word] = phonemes
    return entries

def read_spanish_dict():
    """Read Spanish dictionary if available."""
    edict_path = os.path.join(CLF_DIR, "edict.txt")
    entries = {}
    if os.path.exists(edict_path):
        with open(edict_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith(";"):
                    continue
                parts = line.split("/")
                if len(parts) < 2:
                    continue
                jp_word = parts[0].strip()
                for reading in parts[1:]:
                    reading = reading.strip()
                    if reading and reading[0].isalpha():
                        entries[reading.lower()] = jp_word
    return entries

def read_japanese_romaji_dict():
    """Read the ORIGINAL Japanese romaji dict. Returns dict: romaji -> phoneme list."""
    path = os.path.join(CLF_DIR, "japanese-romaji-phones.txt")
    if not os.path.exists(path):
        return {}
    phonemes = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                phonemes.append(line.split()[0])
    return phonemes

# ── Text to IPA via espeak-ng ───────────────────────────────────────

def text_to_ipa(text, lang="en"):
    """Convert text to IPA using espeak-ng. Returns cleaned IPA string."""
    try:
        result = subprocess.run(
            ["espeak-ng", "-v", lang, "--ipa", "-q"],
            input=text.encode("utf-8"),
            capture_output=True,
            timeout=10
        )
        raw = result.stdout.decode("utf-8").strip()
        return _clean_espeak_ipa(raw)
    except FileNotFoundError:
        print("  ERROR: espeak-ng not found. Install it:")
        print("    pacman -S mingw-w64-x86_64-espeak-ng")
        sys.exit(1)
    except subprocess.TimeoutExpired:
        return ""

def _clean_ipa(raw_ipa):
    """Clean espeak IPA output: remove stress marks, length marks, language tags."""
    return _clean_espeak_ipa(raw_ipa)

def test_espeak():
    """Test if espeak-ng is available and working."""
    try:
        result = subprocess.run(
            ["espeak-ng", "-v", "en", "--ipa", "-q", "hello"],
            capture_output=True, timeout=10
        )
        output = result.stdout.decode("utf-8").strip()
        if output:
            print("  espeak-ng working.")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    print("  WARNING: espeak-ng not available. Will use CMUdict only.")
    return False

# ── ARPAbet to IPA (for English CMUdict) ────────────────────────────

def arpabet_to_ipa_string(arpabet_phonemes):
    """Convert ARPAbet phoneme list to IPA string using internal codes."""
    from synthv_languages import SYNTHV_LANGUAGES
    eng_phonemes = SYNTHV_LANGUAGES["english"]["phonemes"]
    return "".join(eng_phonemes.get(p, "") for p in arpabet_phonemes if p in eng_phonemes)

def arpabet_to_ipa_list(ipa_string):
    """Convert an IPA string to ARPAbet phoneme list using greedy matching."""
    from synthv_languages import _ARPABET_TO_IPA, _build_ipa_table
    table = _build_ipa_table("english")
    result = []
    i = 0
    while i < len(ipa_string):
        matched = False
        for ipa_code, phoneme in table:
            if ipa_string[i:i+len(ipa_code)] == ipa_code:
                result.append(phoneme)
                i += len(ipa_code)
                matched = True
                break
        if not matched:
            i += 1
    return result


def read_edict_readings():
    """Read edict.txt and extract romaji readings from kana in brackets.
    Returns dict: romaji -> kana original."""
    edict_path = os.path.join(CLF_DIR, "edict.txt")
    if not os.path.exists(edict_path):
        print(f"  WARNING: {edict_path} not found")
        return {}
    readings = {}
    with open(edict_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            matches = re.findall(r'\[([^\]]+)\]', line)
            for kana in matches:
                romaji = kana_to_romaji(kana).lower()
                romaji = re.sub(r'[^a-z]', '', romaji)
                if romaji and len(romaji) >= 2:
                    if romaji not in readings:
                        readings[romaji] = kana
    return readings

# ── Language-specific espeak codes ──────────────────────────────────

ESPEAK_LANG = {
    "english": "en", "japanese": "ja", "mandarin": "cmn",
    "cantonese": "yue", "spanish": "es",
}

# ── Stock X-SAMPA source dictionaries ────────────────────────────────

_XSAMPA_DICT_FILES = {
    "mandarin": "mandarin-xsampa-dict.txt",
    "cantonese": "cantonese-xsampa-dict.txt",
    "spanish": "spanish-xsampa-dict.txt",
}

def read_stock_xsampa_dict(lang):
    """Read the stock X-SAMPA dictionary for a source language (pinyin /
    jyutping / Spanish orthography keys). Prefers the live install directory.
    Returns dict: key -> list of source-language phoneme tokens."""
    fname = _XSAMPA_DICT_FILES[lang]
    backup_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "backups", "v1_clf_swap_working_20260820_193734", "clf-backup", fname)
    path = os.path.join(CLF_DIR, fname)
    if not os.path.exists(path):
        path = backup_path
    if not os.path.exists(path):
        print(f"  WARNING: stock {fname} not found")
        return {}
    entries = {}
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            entries[parts[0].lower()] = parts[1:]
    return entries


def _source_tokens_to_target(tokens, source_lang, target_lang):
    """Convert source-language phoneme tokens (from a stock X-SAMPA dict) to
    target-language tokens via the shared IPA pivot. Returns None on failure."""
    tbl = SYNTHV_LANGUAGES[source_lang]["phonemes"]
    ipa_parts = []
    for t in tokens:
        ipa = tbl.get(t)
        if not ipa or ipa == "_":
            return None
        ipa_parts.append(ipa)
    return ipa_to_target_phoneme("".join(ipa_parts), target_lang)


# ── Dictionary generation ───────────────────────────────────────────

def read_japanese_romaji_dict_entries():
    """Read the ORIGINAL Japanese romaji dictionary. Returns dict: romaji -> Japanese phoneme list.
    Reads from the v1 backup to avoid contamination from previously injected entries."""
    backup_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "backups", "v1_clf_swap_working_20260820_193734", "clf-backup", "japanese-romaji-dict.txt")
    path = backup_path if os.path.exists(backup_path) else os.path.join(CLF_DIR, "japanese-romaji-dict.txt")
    if not os.path.exists(path):
        print(f"  WARNING: {path} not found")
        return {}
    entries = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            word = parts[0]
            if not word or not word[0].isalpha():
                continue
            phonemes = parts[1:]
            entries[word.lower()] = phonemes
    return entries


_HIRAGANA_TO_ROMAJI = {
    'あ': 'a', 'い': 'i', 'う': 'u', 'え': 'e', 'お': 'o',
    'か': 'ka', 'き': 'ki', 'く': 'ku', 'け': 'ke', 'こ': 'ko',
    'さ': 'sa', 'し': 'shi', 'す': 'su', 'せ': 'se', 'そ': 'so',
    'た': 'ta', 'ち': 'chi', 'つ': 'tsu', 'て': 'te', 'と': 'to',
    'な': 'na', 'に': 'ni', 'ぬ': 'nu', 'ね': 'ne', 'の': 'no',
    'は': 'ha', 'ひ': 'hi', 'ふ': 'fu', 'へ': 'he', 'ほ': 'ho',
    'ま': 'ma', 'み': 'mi', 'む': 'mu', 'め': 'me', 'も': 'mo',
    'や': 'ya', 'ゆ': 'yu', 'よ': 'yo',
    'ら': 'ra', 'り': 'ri', 'る': 'ru', 'れ': 're', 'ろ': 'ro',
    'わ': 'wa', 'ゐ': 'wi', 'ゑ': 'we', 'を': 'wo',
    'ん': 'n',
    'が': 'ga', 'ぎ': 'gi', 'ぐ': 'gu', 'げ': 'ge', 'ご': 'go',
    'ざ': 'za', 'じ': 'ji', 'ず': 'zu', 'ぜ': 'ze', 'ぞ': 'zo',
    'だ': 'da', 'ぢ': 'di', 'づ': 'du', 'で': 'de', 'ど': 'do',
    'ば': 'ba', 'び': 'bi', 'ぶ': 'bu', 'べ': 'be', 'ぼ': 'bo',
    'ぱ': 'pa', 'ぴ': 'pi', 'ぷ': 'pu', 'ぺ': 'pe', 'ぽ': 'po',
    'きゃ': 'kya', 'きゅ': 'kyu', 'きょ': 'kyo',
    'しゃ': 'sha', 'しゅ': 'shu', 'しょ': 'sho',
    'ちゃ': 'cha', 'ちゅ': 'chu', 'ちょ': 'cho',
    'にゃ': 'nya', 'にゅ': 'nyu', 'にょ': 'nyo',
    'ひゃ': 'hya', 'ひゅ': 'hyu', 'ひょ': 'hyo',
    'みゃ': 'mya', 'みゅ': 'myu', 'みょ': 'myo',
    'りゃ': 'rya', 'りゅ': 'ryu', 'りょ': 'ryo',
    'ぎゃ': 'gya', 'ぎゅ': 'gyu', 'ぎょ': 'gyo',
    'じゃ': 'ja', 'じゅ': 'ju', 'じょ': 'jo',
    'びゃ': 'bya', 'びゅ': 'byu', 'びょ': 'byo',
    'ぴゃ': 'pya', 'ぴゅ': 'pyu', 'ぴょ': 'pyo',
    'てゃ': 'tya', 'てゅ': 'tyu', 'てょ': 'tyo',
    'でゃ': 'dya', 'でゅ': 'dyu', 'でょ': 'dyo',
    'ゃ': 'ya', 'ゅ': 'yu', 'ょ': 'yo',
    'っ': '', 'ぁ': 'a', 'ぃ': 'i', 'ぅ': 'u', 'ぇ': 'e', 'ぉ': 'o',
    'ー': '', '・': '',
}

_KATAKANA_TO_ROMAJI = {}
for _k, _v in _HIRAGANA_TO_ROMAJI.items():
    if len(_k) == 1:
        _KATAKANA_TO_ROMAJI[chr(ord(_k) + 0x60)] = _v
_KATAKANA_TO_ROMAJI['ヴ'] = 'vu'

for _combo, _rom in [('キャ', 'kya'), ('キュ', 'kyu'), ('キョ', 'kyo'),
                      ('シャ', 'sha'), ('シュ', 'shu'), ('ショ', 'sho'),
                      ('チャ', 'cha'), ('チュ', 'chu'), ('チョ', 'cho'),
                      ('ニャ', 'nya'), ('ニュ', 'nyu'), ('ニョ', 'nyo'),
                      ('ヒャ', 'hya'), ('ヒュ', 'hyu'), ('ヒョ', 'hyo'),
                      ('ミャ', 'mya'), ('ミュ', 'myu'), ('ミョ', 'myo'),
                      ('リャ', 'rya'), ('リュ', 'ryu'), ('リョ', 'ryo'),
                      ('ギャ', 'gya'), ('ギュ', 'gyu'), ('ギョ', 'gyo'),
                      ('ジャ', 'ja'), ('ジュ', 'ju'), ('ジョ', 'jo'),
                      ('ビャ', 'bya'), ('ビュ', 'byu'), ('ビョ', 'byo'),
                      ('ピャ', 'pya'), ('ピュ', 'pyu'), ('ピョ', 'pyo'),
                      ('テャ', 'tya'), ('テュ', 'tyu'), ('テョ', 'tyo'),
                      ('デャ', 'dya'), ('デュ', 'dyu'), ('デョ', 'dyo'),
                      ('ファ', 'fa'), ('フィ', 'fi'), ('フェ', 'fe'), ('フォ', 'fo'),
                      ('ウィ', 'wi'), ('ウェ', 'we'), ('ウォ', 'wo'),
                      ('ヴァ', 'va'), ('ヴィ', 'vi'), ('ヴェ', 've'), ('ヴォ', 'vo')]:
    _KATAKANA_TO_ROMAJI[_combo] = _rom


def kana_to_romaji(text):
    """Convert hiragana/katakana text to romaji."""
    result = []
    i = 0
    while i < len(text):
        ch = text[i]
        if '\u3040' <= ch <= '\u309f':
            two = ch + (text[i + 1] if i + 1 < len(text) else '')
            if two in _HIRAGANA_TO_ROMAJI and len(_HIRAGANA_TO_ROMAJI[two]) > 1:
                result.append(_HIRAGANA_TO_ROMAJI[two])
                i += 2
                continue
            result.append(_HIRAGANA_TO_ROMAJI.get(ch, ch))
            i += 1
        elif '\u30a0' <= ch <= '\u30ff':
            two = ch + (text[i + 1] if i + 1 < len(text) else '')
            if two in _KATAKANA_TO_ROMAJI and len(_KATAKANA_TO_ROMAJI[two]) > 1:
                result.append(_KATAKANA_TO_ROMAJI[two])
                i += 2
                continue
            result.append(_KATAKANA_TO_ROMAJI.get(ch, ch))
            i += 1
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


# Reverse map for generating kana lyric keys. Includes common alternate
# romanizations (si/shi, tu/tsu, hu/fu, zi/ji, ...) so any spelling a user
# might type round-trips to the same kana.
_ROMAJI_TO_KANA = {}
# First occurrence wins: full-size kana precede small variants in the
# table, and digraphs (きゃ...) contribute their 3-letter romaji.
for _kana, _rom in _HIRAGANA_TO_ROMAJI.items():
    if _rom and '\u3040' <= _kana <= '\u309f':
        _ROMAJI_TO_KANA.setdefault(_rom, _kana)
for _rom, _kana in [
    ("shi", "し"), ("si", "し"), ("chi", "ち"), ("ti", "ち"),
    ("tsu", "つ"), ("tu", "つ"), ("fu", "ふ"), ("hu", "ふ"),
    ("ji", "じ"), ("zi", "じ"), ("di", "ぢ"), ("du", "づ"),
    ("sha", "しゃ"), ("sya", "しゃ"), ("cha", "ちゃ"),
    ("cya", "ちゃ"), ("tya", "ちゃ"), ("ja", "じゃ"), ("jya", "じゃ"),
    ("zya", "じゃ"), ("dya", "ぢゃ"),
    ("shu", "しゅ"), ("syu", "しゅ"), ("chu", "ちゅ"), ("cyu", "ちゅ"),
    ("tyu", "てゅ"), ("ju", "じゅ"), ("jyu", "じゅ"), ("zyu", "じゅ"),
    ("dyu", "でゅ"),
    ("sho", "しょ"), ("syo", "しょ"), ("cho", "ちょ"), ("cyo", "ちょ"),
    ("tyo", "てょ"), ("jo", "じょ"), ("jyo", "じょ"), ("zyo", "じょ"),
    ("dyo", "でょ"),
    ("she", "しえ"), ("che", "ちえ"), ("je", "じえ"),
    ("wi", "うぃ"), ("we", "うぇ"),
    ("va", "ゔぁ"), ("vi", "ゔぃ"), ("vu", "ゔ"), ("ve", "ゔぇ"), ("vo", "ゔぉ"),
    ("fa", "ふぁ"), ("fi", "ふぃ"), ("fe", "ふぇ"), ("fo", "ふぉ"),
    ("n", "ん"), ("wo", "を"),
]:
    _ROMAJI_TO_KANA.setdefault(_rom, _kana)


def _romaji_to_kana(text):
    """Convert a romaji string to hiragana. Returns None when the string
    cannot be fully mapped (used to synthesize kana dictionary keys)."""
    t = text.lower()
    if not t or not t.isalpha():
        return None
    out = []
    i = 0
    n = len(t)
    while i < n:
        ch = t[i]
        nxt = t[i + 1] if i + 1 < n else ''
        # Gemination: doubled consonant -> sokuon + retry. Must run before
        # the table match or bare "k"/"t"/... would win. "n" is excluded:
        # doubled n is moraic nasal + syllable ("konnichiwa" -> こ・ん・に...).
        if ch == nxt and ch not in 'aiueon':
            out.append('っ')
            i += 1
            continue
        matched = False
        for length in (3, 2, 1):
            seg = t[i:i + length]
            if len(seg) == length and seg in _ROMAJI_TO_KANA:
                out.append(_ROMAJI_TO_KANA[seg])
                i += length
                matched = True
                break
        if matched:
            continue
        # Moraic nasal before another consonant.
        if ch == 'n' and nxt and nxt not in 'aiueoy':
            out.append('ん')
            i += 1
            continue
        return None
    return ''.join(out)


def _decompose_japanese_syllables(word, syllable_dict):
    """Try to decompose a Japanese word into known kana syllables.
    Returns list of Japanese phoneme lists, or None if decomposition fails."""
    word = word.lower()
    result = []
    i = 0
    while i < len(word):
        matched = False
        for length in range(min(4, len(word) - i), 0, -1):
            chunk = word[i:i+length]
            if chunk in syllable_dict:
                result.extend(syllable_dict[chunk])
                i += length
                matched = True
                break
        if not matched:
            return None
    return result


def generate_source_entries(source_lang):
    """Generate word -> phoneme entries for source language.
    For English: returns word -> ARPAbet phoneme list.
    For Japanese: returns word -> (type, data) tuples.
    For others: returns word -> (type, data) tuples.
    """
    entries = {}
    
    if source_lang == "english":
        print("  Reading CMUdict...")
        cmudict = read_cmudict()
        print(f"  Got {len(cmudict)} English words")
        return cmudict
    
    if source_lang == "japanese":
        print("  Reading Japanese romaji dictionary...")
        jp_dict = read_japanese_romaji_dict_entries()
        print(f"  Got {len(jp_dict)} Japanese syllable entries")
        
        for word, phonemes in jp_dict.items():
            entries[word] = ("phonemes", phonemes)
        
        print("  Reading edict.txt for additional readings...")
        edict_readings = read_edict_readings()
        print(f"  Got {len(edict_readings)} edict readings")
        
        edict_decomposed = 0
        edict_failed = 0
        for romaji in edict_readings:
            if romaji not in entries:
                result = _decompose_japanese_syllables(romaji, jp_dict)
                if result:
                    entries[romaji] = ("phonemes", result)
                    edict_decomposed += 1
                else:
                    edict_failed += 1
        print(f"  Decomposed {edict_decomposed} edict words ({edict_failed} failed)")
        
        words = _get_common_words(source_lang)
        decomposed = 0
        for word in words:
            if word.lower() not in entries:
                result = _decompose_japanese_syllables(word, jp_dict)
                if result:
                    entries[word] = ("phonemes", result)
                    decomposed += 1
        print(f"  Decomposed {decomposed} additional words into syllables")

        # Add kana-keyed duplicates so hiragana/katakana lyrics work in
        # foreign voicebanks (SynthV looks up lyrics exactly as typed).
        # Only ever merged into non-Japanese target dictionaries because a
        # Japanese voicebank handles kana natively.
        kana_added = 0
        for table in (_HIRAGANA_TO_ROMAJI, _KATAKANA_TO_ROMAJI):
            for kana, romaji in table.items():
                if romaji and romaji.isalpha() and kana not in entries \
                        and romaji in entries:
                    entries[kana] = entries[romaji]
                    kana_added += 1
        word_kana_added = 0
        for romaji in list(entries.keys()):
            if len(romaji) < 2:
                continue
            kana = _romaji_to_kana(romaji)
            if not kana or kana == romaji:
                continue
            # Words romanized with final "wa" are conventionally written
            # with ha (topic particle): konnichiwa -> こんにちは/こんにちわ.
            variants = [kana]
            if kana.endswith('わ'):
                variants.append(kana[:-1] + 'は')
            for v in variants:
                if v not in entries:
                    entries[v] = entries[romaji]
                    word_kana_added += 1
                # Katakana twin for each variant.
                kat = ''.join(chr(ord(c) + 0x60)
                              if '\u3041' <= c <= '\u3096' else c for c in v)
                if kat != v and kat not in entries:
                    entries[kat] = entries[romaji]
                    word_kana_added += 1
        print(f"  Added {kana_added} per-mora kana keys "
              f"({word_kana_added} whole-word kana)")

        return entries
    
    if source_lang in _XSAMPA_DICT_FILES:
        print(f"  Reading stock {source_lang} dictionary...")
        stock = read_stock_xsampa_dict(source_lang)
        print(f"  Got {len(stock)} stock dictionary entries")
        for key, tokens in stock.items():
            if key.isalpha():
                # Stock entries take priority over the espeak supplements
                # below (dict insertion order: first write wins).
                entries[key] = ("tokens", tokens)

    espeak_code = ESPEAK_LANG.get(source_lang)
    if espeak_code and HAS_ESPEAK:
        print(f"  Using espeak-ng for {source_lang}...")
        words = _get_common_words(source_lang)
        for word in words:
            ipa = text_to_ipa(word, espeak_code)
            if ipa:
                entries[word] = ("ipa", ipa)
        print(f"  Converted {len(entries)} words via espeak-ng")
    
    return entries

def _get_common_words(lang):
    """Get a list of common words for a language."""
    if lang == "english":
        cmudict = read_cmudict()
        return list(cmudict.keys())
    
    common_words = {
        "japanese": [
            "konnichiwa", "sayounara", "arigatou", "sumimasen", "ohayou",
            "oyasumi", "gomen", "daijoubu", "sugoi", "kawaii",
            "iku", "kuru", "taberu", "nomu", "miru",
            "sakura", "sensei", "gakusei", "tomodachi",
            "ichi", "ni", "san", "shi", "go",
            "watashi", "anata", "kare", "kanojo", "wareta",
            "hon", "mise", "ie", "eki", "densha",
            "aisu", "ringo", "banana", "mizu", "ocha",
            "ame", "yuki", "kaze", "hana", "mori",
            "yama", "umi", "sora", "tsuki", "hi",
            "asa", "hiru", "yoru", "kyou", "ashita",
            "ganbarou", "douzo", "kudasai", "tasukete", "gomen nasai",
            "shiroi", "kuroi", "akai", "aoi", "kiiroi",
            "ookii", "chiisai", "atarashii", "furui", "ii",
            "warau", "naku", "yomu", "kaku", "hanasu",
            "okiru", "neru", "aruku", "hashiru", "tobu",
            "oyogu", "kau", "toru", "ageru", "morau",
            "shimasu", "desu", "masu", "mimasu", "kikimasu",
            "hairu", "deru", "iru", "oru", "kakaru",
        ],
        "spanish": [
            "hola", "adios", "gracias", "por favor", "lo siento",
            "buenos dias", "buenas noches", "buenas tardes",
            "como estas", "me llamo", "mucho gusto",
            "si", "no", "tal vez", "siempre", "nunca",
            "amor", "vida", "mundo", "tiempo", "dia",
            "casa", "perro", "gato", "libro", "agua",
        ],
        "mandarin": [
            "nihao", "xiexie", "zaijian", "duibuqi", "meiguanxi",
            "wo", "ni", "ta", "women", "nimen",
            "shi", "bu", "hao", "da", "xiao",
            "ren", "tian", "di", "shui", "huo",
        ],
        "cantonese": [
            "neihou", "douhjeh", "joihin", "mhhouyisi",
            "ngo", "neih", "keuih", "ngoideih",
            "haih", "mhhaih", "hou", "daaih", "sai",
        ],
        "korean": [
            "annyeong", "gamsahamnida", "mianhamnida",
            "na", "neo", "uri", "ni",
            "eot", "ne", "ani", "joh", "keun",
        ],
        "french": [
            "bonjour", "merci", "au revoir", "s'il vous plait",
            "je", "tu", "il", "elle", "nous",
            "oui", "non", "peut-etre", "toujours", "jamais",
            "amour", "vie", "monde", "temps", "jour",
        ],
        "german": [
            "hallo", "danke", "auf wiedersehen", "bitte",
            "ich", "du", "er", "sie", "wir",
            "ja", "nein", "vielleicht", "immer", "nie",
            "liebe", "leben", "welt", "zeit", "tag",
        ],
        "italian": [
            "ciao", "grazie", "arrivederci", "per favore",
            "io", "tu", "lui", "lei", "noi",
            "si", "no", "forse", "sempre", "mai",
            "amore", "vita", "mondo", "tempo", "giorno",
        ],
        "portuguese": [
            "ola", "obrigado", "adeus", "por favor",
            "eu", "tu", "ele", "ela", "nos",
            "sim", "nao", "talvez", "sempre", "nunca",
            "amor", "vida", "mundo", "tempo", "dia",
        ],
        "russian": [
            "privet", "spasibo", "do svidaniya", "pozhaluysta",
            "ya", "ty", "on", "ona", "my",
            "da", "net", "mozhet", "vsegda", "nikogda",
            "lyubov", "zhizn", "mir", "vremya", "den",
        ],
        "hindi": [
            "namaste", "dhanyavaad", "maaf kijiye",
            "main", "tum", "woh", "hum",
            "haan", "nahin", "shayad", "hamesha", "kabhi",
            "pyaar", "zindagi", "duniya", "samay", "din",
        ],
        "arabic": [
            "marhaba", "shukran", "maa as-salama",
            "ana", "anta", "huwa", "nahnu",
            "naam", "laa", "rubbama", "daaaiman", "abada",
            "hubb", "hayat", "aalama", "waqt", "yawm",
        ],
    }
    
    words = common_words.get(lang, [])
    if not words:
        print(f"  WARNING: No word list for {lang}. Add words to _get_common_words().")
    return words

# ── Main generation ─────────────────────────────────────────────────

def _convert_source_entries(source_lang, target_lang, source_entries):
    """Convert one source language's entries to target phonemes.
    Returns (converted dict, failed count)."""
    converted = {}
    failed = 0
    mapping = SOURCE_TO_TARGET.get((source_lang, target_lang))

    if source_lang == "english":
        for word, arpabet_phonemes in source_entries.items():
            target_phoneme_list = arpabet_to_target(arpabet_phonemes, target_lang)
            if target_phoneme_list:
                converted[word] = target_phoneme_list
            else:
                failed += 1
    elif source_lang == "japanese" and target_lang == "english":
        for word, (entry_type, data) in source_entries.items():
            if entry_type == "phonemes":
                target_phoneme_list = []
                for ph in data:
                    mapped = _JAPANESE_TO_ENGLISH.get(ph, None)
                    if mapped is None:
                        failed += 1
                        break
                    elif mapped:
                        target_phoneme_list.extend(mapped.split())
                else:
                    if target_phoneme_list:
                        converted[word] = target_phoneme_list
                    else:
                        failed += 1
            elif entry_type == "ipa":
                from synthv_languages import arpabet_to_target as _a2t
                ipa_list = arpabet_to_ipa_list(data)
                if ipa_list:
                    target_phoneme_list = _a2t(ipa_list, target_lang)
                    if target_phoneme_list:
                        converted[word] = target_phoneme_list
                    else:
                        failed += 1
                else:
                    failed += 1
    elif mapping:
        print(f"  Using direct {source_lang} -> {target_lang} mapping")
        for word, entry in source_entries.items():
            # Entries may be raw phoneme lists or ("phonemes"/"ipa", data) tuples.
            if isinstance(entry, tuple):
                entry_type, data = entry
                if entry_type != "phonemes":
                    target_phoneme_list = ipa_to_target_phoneme(data, target_lang)
                    if target_phoneme_list:
                        converted[word] = target_phoneme_list
                    else:
                        failed += 1
                    continue
                source_phonemes = data
            else:
                source_phonemes = entry
            target_phoneme_list = []
            for ph in source_phonemes:
                # Empty mapping ("cl": "") means silent token -- skip it;
                # missing key (None) means unconvertible.
                mapped = mapping.get(ph)
                if mapped is None:
                    failed += 1
                    break
                elif mapped:
                    target_phoneme_list.extend(mapped.split())
            else:
                if target_phoneme_list:
                    converted[word] = target_phoneme_list
    else:
        for word, entry in source_entries.items():
            if isinstance(entry, tuple) and entry[0] == "tokens":
                # Stock dictionary entry: source-language phoneme tokens.
                ph = _source_tokens_to_target(entry[1], source_lang, target_lang)
                if ph:
                    converted[word] = ph
                else:
                    failed += 1
                continue
            ipa = entry[1] if isinstance(entry, tuple) else entry
            target_phoneme_list = ipa_to_target_phoneme(ipa, target_lang)
            if target_phoneme_list:
                converted[word] = target_phoneme_list
            else:
                failed += 1

    return converted, failed


def _original_target_dict_lines(target_dict_name):
    """Read the pristine original target dictionary so its native words survive.
    Prefers the live install directory (clean unless a deploy is mid-flight);
    falls back to the v1 backup."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(CLF_DIR, target_dict_name),
        os.path.join(script_dir, "backups", "v1_clf_swap_working_20260820_193734",
                     "clf-backup", target_dict_name),
    ]
    for path in candidates:
        if os.path.exists(path):
            print(f"  Including original entries from: {path}")
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                return [line.rstrip("\n\r") for line in f if line.strip()]
    print(f"  WARNING: no original '{target_dict_name}' found anywhere;")
    print("  output will lack the target language's own words!")
    return []


def generate_dictionary(source_langs, target_lang):
    """Generate expanded target language dictionary merging words from
    multiple source languages. source_langs is a list; earlier sources
    win when the same word appears in several."""
    single = source_langs[0] if len(source_langs) == 1 else None
    label = single if single else "+".join(source_langs)
    print(f"\nGenerating {label} -> {target_lang} dictionary...")

    for s in source_langs:
        if s not in SYNTHV_LANGUAGES:
            print(f"  ERROR: Unknown source language '{s}'")
            print(f"  Available: {', '.join(SYNTHV_LANGUAGES.keys())}")
            return False

    if target_lang not in SYNTHV_LANGUAGES:
        print(f"  ERROR: Unknown target language '{target_lang}'")
        print(f"  Available: {', '.join(SYNTHV_LANGUAGES.keys())}")
        return False

    source_langs = [s for s in source_langs if s != target_lang]
    if not source_langs:
        print(f"  All sources match the target language. No conversion needed.")
        return False

    # Conversion quality order. Exact cmudict ARPAbet always first. For an
    # English target, Japanese romaji outranks the pinyin/jyutping/Spanish
    # dictionaries -- otherwise their syllable keys (o, te, to, ...) steal
    # common romaji morae. For pinyin/jyutping/Spanish TARGETS the reverse
    # holds: those languages' own romanizations must beat Japanese morae,
    # so Japanese drops to last there.
    def _src_priority(s):
        if s == "english":
            return 0
        if s == "japanese":
            return 1 if target_lang == "english" else 3
        return 2
    source_langs = sorted(source_langs, key=_src_priority)

    target_info = SYNTHV_LANGUAGES[target_lang]
    target_phonemes = target_info["phonemes"]

    target_dict_name = target_info.get("dict_file")
    if not target_dict_name:
        mapping = {
            "english": "cmudict-07b.txt",
            "japanese": "japanese-romaji-dict.txt",
            "mandarin": "mandarin-xsampa-dict.txt",
            "cantonese": "cantonese-xsampa-dict.txt",
            "spanish": "spanish-xsampa-dict.txt",
        }
        target_dict_name = mapping.get(target_lang, f"{target_lang}-dict.txt")

    print(f"  Target: {target_info['name']} ({len([p for p, i in target_phonemes.items() if i != '_'])} phonemes)")

    merged = {}
    total_failed = 0

    for source_lang in source_langs:
        print(f"\n  === Source: {SYNTHV_LANGUAGES[source_lang]['name']} ===")
        source_entries = generate_source_entries(source_lang)
        if not source_entries:
            print(f"  WARNING: No source entries generated for {source_lang}, skipping")
            continue

        print(f"  Converting {len(source_entries)} words to target phonemes...")
        converted, failed = _convert_source_entries(source_lang, target_lang, source_entries)
        print(f"  Converted: {len(converted)} words, Failed: {failed}")

        added = 0
        for word, phonemes in converted.items():
            if word not in merged:
                merged[word] = phonemes
                added += 1
        print(f"  Merged {added} new words (duplicates keep first source)")
        total_failed += failed

    if not merged:
        print(f"  ERROR: No entries converted from any source")
        return False

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, target_dict_name)

    # Original target-dictionary entries first, converted entries second.
    # The dedupe pass below keeps the LAST occurrence per word, so foreign
    # pronunciations override native ones while native-only words survive.
    orig_lines = _original_target_dict_lines(target_dict_name)

    with open(out_path, "w", encoding="utf-8") as f:
        for line in orig_lines:
            f.write(line + "\n")
        for word in sorted(merged.keys()):
            phoneme_str = " ".join(merged[word])
            f.write(f"{word} {phoneme_str}\n")

    entries = {}
    with open(out_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n\r")
            parts = line.split(None, 1)
            if len(parts) == 2:
                entries[parts[0].lower()] = line
            else:
                entries[line] = line

    if target_lang == "english":
        # Keep cmudict's pronunciation for "a"; "i" must NOT be protected:
        # typed romaji/kana い has to resolve to the Japanese "iy" sound,
        # not cmudict's letter name entry ("ay").
        orig_by_word = {}
        for line in orig_lines:
            parts = line.split(None, 1)
            if len(parts) == 2:
                orig_by_word.setdefault(parts[0].lower(), line)
        restored = [w for w in ("a",) if w in orig_by_word]
        for w in restored:
            entries[w] = orig_by_word[w]
        if restored:
            print(f"  Protected original pronunciations: {', '.join(restored)}")

    with open(out_path, "w", encoding="utf-8-sig") as f:
        for key in sorted(entries.keys()):
            f.write(entries[key] + "\n")

    print(f"\n  Written to: {out_path}")
    total_lines = sum(1 for _ in open(out_path, "r", encoding="utf-8-sig"))
    print(f"  Total entries: {total_lines} (failed conversions: {total_failed})")

    if "japanese" in source_langs:
        _generate_kana_dict()

    return True


def _generate_kana_dict():
    """Generate a modified japanese-romaji-dict.txt with hiragana-keyed
    entries so SynthV's Japanese phonemizer can handle kana input directly.
    This bypasses the English phonemizer's allophonic rules (T-flapping, etc.)."""
    jp_dict_name = "japanese-romaji-dict.txt"

    base_entries = read_japanese_romaji_dict_entries()
    if not base_entries:
        print("  WARNING: No Japanese romaji entries found, skipping kana dict")
        return

    merged = {}
    for romaji, phonemes in base_entries.items():
        merged[romaji] = phonemes

    for romaji, phonemes in list(base_entries.items()):
        hira = _romaji_to_kana(romaji)
        if hira and hira != romaji and hira not in merged:
            merged[hira] = phonemes

    edict_readings = read_edict_readings()
    for romaji, kana_orig in edict_readings.items():
        if romaji in merged:
            continue
        result = _decompose_japanese_syllables(romaji, base_entries)
        if result:
            merged[kana_orig] = result
            kata = ''.join(chr(ord(c) + 0x60)
                          if '\u3041' <= c <= '\u3096' else c for c in kana_orig)
            if kata != kana_orig and kata not in merged:
                merged[kata] = result

    for table in (_HIRAGANA_TO_ROMAJI, _KATAKANA_TO_ROMAJI):
        for kana, romaji in table.items():
            if not romaji or not romaji.isalpha():
                continue
            if kana in merged:
                continue
            if romaji in merged:
                merged[kana] = merged[romaji]

    out_path = os.path.join(OUTPUT_DIR, jp_dict_name)
    with open(out_path, "w", encoding="utf-8") as f:
        for key in sorted(merged.keys()):
            phoneme_str = " ".join(merged[key])
            f.write(f"{key} {phoneme_str}\n")

    total = sum(1 for _ in open(out_path, encoding="utf-8"))
    print(f"\n  Kana dict written to: {out_path}")
    print(f"  Kana dict entries: {total}")


# ── Main ────────────────────────────────────────────────────────────

HAS_ESPEAK = False

def main():
    global HAS_ESPEAK
    HAS_ESPEAK = test_espeak()
    parser = argparse.ArgumentParser(description="SynthV multi-language dictionary generator")
    parser.add_argument("--source", "-s", action="append", default=[],
                        help="Source language(s) (text you type). Repeat the flag or "
                             "separate multiple languages with commas, e.g. "
                             "--source japanese,mandarin,spanish")
    parser.add_argument("--target", "-t", help="Target language (voicebank language)")
    parser.add_argument("--list", "-l", action="store_true", help="List all supported languages")
    parser.add_argument("--all", "-a", action="store_true", help="Generate dictionaries for all source->target pairs")
    args = parser.parse_args()

    if args.list:
        print("\nSupported SynthV languages:")
        list_languages()
        return

    if args.all:
        langs = list(SYNTHV_LANGUAGES.keys())
        for src in langs:
            for tgt in langs:
                if src != tgt:
                    generate_dictionary([src], tgt)
        return

    # Flatten repeated flags and comma-separated values into one list.
    sources = []
    for s in args.source:
        for part in s.split(","):
            part = part.strip().lower()
            if part and part not in sources:
                sources.append(part)

    if not sources or not args.target:
        parser.print_help()
        return

    generate_dictionary(sources, args.target)

if __name__ == "__main__":
    main()
