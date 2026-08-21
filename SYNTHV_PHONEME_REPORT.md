# Synthesizer V (SynthV) Phoneme Sets & Language Support — Comprehensive Research Report

> Compiled 2026-08-20 from: local Synthesizer V Studio 2 Pro installation (`C:\Program Files\Synthesizer V Studio 2 Pro\clf-data\*`), Dreamtonics official docs/forum, manual.synthv.info, synthv.info, slidingwall's SynthV Dictionaries, honki-bobo/synthv_translator (local copy under `reference\synthv_translator\`), and this project's own `dll\phoneme_map.cpp`.

---

## 1. Language Support Overview (by version)

| Version | Languages | Notation |
|---|---|---|
| SV Studio 1.x Pro | English, Japanese, Mandarin Chinese | ARPABET / Romaji / X-SAMPA |
| SV Studio 1.9.0 (Jun 2023) | + Cantonese | X-SAMPA |
| SV Studio 1.10+ (2023–24) | + Spanish (experimental → full) | X-SAMPA |
| **SV Studio 2 Pro (Mar 2025)** | + **Korean** | X-SAMPA |
| **SV2 2.3.0 Technical Preview (May 2026)** | + French, German, Brazilian Portuguese (**experimental**, v204 voices; phoneme sets explicitly *not frozen*, not yet in official phoneme reference) | X-SAMPA-based (nasals seen as `E_~`, `O_~`, `R` etc.) |

- **Cross-Lingual Synthesis** (Pro, AI voices): any AI voice can sing in *any* supported language regardless of native language; per-note language override available. Standard (non-AI) voices are locked to their native language.
- Ground-truth phoneme files live in `<install>\clf-data\`:
  - `english-arpabet-phones.txt`, `japanese-romaji-phones.txt`, `mandarin-xsampa-phones.txt`, `cantonese-xsampa-phones.txt`, `spanish-xsampa-phones.txt`, `korean-xsampa-phones.txt`
  - Plus G2P resources: `cmudict-07b.txt`, `edict.txt`, `japanese-tokenizer.data`, `cedict.txt`/`cedict-canto.txt`, `korean-dict.txt`, per-language `-dict.txt` and `-jsm.data` models.
- Special cross-language symbols (all languages): `cl` (glottal stop), `sil`/`pau` (silence), `br` (AI breath). English also has `q` (glottal-stop stop, new in SV2).

---

## 2. Complete Phoneme Inventories with IPA Equivalents

### 2.1 English — Modified ARPABET (`english-arpabet-phones.txt`, 48 entries)

| Symbol | Category | IPA | Example |
|---|---|---|---|
| aa | vowel | ɑ | f**a**r |
| ae | vowel | æ | b**a**t |
| ah | vowel | ʌ | d**u**ck |
| ao | vowel | ɔ(ː) | f**ough**t |
| ax | vowel | ə | replic**a** |
| eh | vowel | ɛ | b**e**d |
| er | vowel | ɚ / əɹ / ɝː | riv**er** |
| ih | vowel | ɪ | s**i**ck |
| iy | vowel | iː | p**ea**k |
| uh | vowel | ʊ | f**u**ll |
| uw | vowel | uː | d**ue** |
| aw | diphthong | aʊ̯ | ab**ou**t |
| ay | diphthong | aɪ̯ | d**y**e |
| ey | diphthong | eɪ̯ | d**ay** |
| ow | diphthong | oʊ̯~o | l**ow** |
| oy | diphthong | ɔɪ̯ | t**oy** |
| b | stop | b | **b**ack |
| d | stop | d | **d**ay |
| g | stop | ɡ | **g**lock |
| k | stop | k | ro**ck** |
| p | stop | p | **p**en |
| t | stop | t | **t**ime |
| dx | stop | ɾ | bu**tt**er (flap) |
| q | stop | ʔ | glottal stop (SV2 only) |
| ch | affricate | tʃ | **ch**alk |
| jh | affricate | dʒ | **j**ust |
| dr | affricate | d̠ɹ | **dr**ive |
| tr | affricate | t̠ɹ | **tr**y |
| dh | fricative | ð | **th**e |
| th | fricative | θ | **th**ing |
| f | fricative | f | **f**ight |
| hh | aspirate | h | **h**igh |
| s | fricative | s | **s**ay |
| sh | fricative | ʃ | **sh**y |
| v | fricative | v | **v**ote |
| z | fricative | z | **z**oo |
| zh | fricative | ʒ | mea**s**ure |
| m | nasal | m | **m**y |
| n | nasal | n | **n**ose |
| ng | nasal | ŋ | si**ng** |
| r | semivowel | ɹ | **r**oad |
| w | semivowel | w | **w**ool |
| y | semivowel | j | **y**acht |
| cl | stop | ʔ | glottal stop |
| pau / sil | silence | – | pauses |
| br | silence | – | AI breath |

### 2.2 Japanese — Romaji-derived (`japanese-romaji-phones.txt`, 42 entries)

| Symbol | Category | IPA | Notes |
|---|---|---|---|
| a | vowel | ä | あ |
| i | vowel | i | い |
| u | vowel | ɯᵝ / ɯ͡β | う (compressed) |
| e | vowel | e̞ | え |
| o | vowel | o̞ | お |
| N | vowel | ɴ ~ m ~ n ~ ŋ | moraic ん (assimilates) |
| t | stop | t | た |
| d | stop | d | だ |
| k | stop | k | か |
| g | stop | ɡ | が |
| b | stop | b | ば |
| p | stop | p | ぱ |
| kw | stop | kʷ | くぁ |
| gw | stop | ɡʷ | ぐぁ |
| ty | stop | tʲ | てゃ |
| dy | stop | dʲ | でゃ |
| ky | stop | kʲ | きゃ |
| gy | stop | ɡʲ | ぎゃ |
| py | stop | pʲ | ぴゃ |
| by | stop | bʲ | びゃ |
| s | fricative | s | さ |
| sh | fricative | ɕ / ʃʲ | しゃ |
| h | aspirate | h | は |
| hy | aspirate | ç | ひゃ |
| f | fricative | ɸ | ふぁ (bilabial) |
| ch | affricate | tɕ | ちゃ |
| j | affricate | dʑ / ʑ / ʒʲ | じゃ |
| z | affricate | z | ざ |
| ts | affricate | ts | つ |
| n | nasal | n | な |
| ny | nasal | ɲ / nʲ | にゃ |
| m | nasal | m | ま |
| my | nasal | mʲ | みゃ |
| r | liquid | ɾ | ら (tap) |
| ry | liquid | ɾʲ | りゃ |
| w | semivowel | w͍ / wᵝ | わ |
| y | semivowel | j | や |
| v | semivowel | v~b | ヴァ |
| cl | stop | ʔ | っ (geminate closure) |
| pau / sil / br | silence | – | |

### 2.3 Mandarin — X-SAMPA (`mandarin-xsampa-phones.txt`, 59 entries)

| Symbol | Category | IPA | Pinyin example |
|---|---|---|---|
| a | vowel | ä | 他 ta |
| A | vowel | ɑ | 狼 lang |
| o | vowel | o̞ | 我 wo |
| @ | vowel | ə | 碰 peng |
| e | vowel | e̞ | 黑 hei |
| 7 | vowel | ɤ | 的 de |
| U | vowel | ʊ | 从 cong |
| u | vowel | u | 无 wu |
| i | vowel | i | 伊 yi |
| i\ | vowel | ɨ | 丝 si |
| i` | vowel | ɨ˞ | 是 shi |
| y | vowel | y | 雨 yu |
| AU | diphthong | aʊ̯ | 好 hao |
| @U | diphthong | oʊ̯ | 都 dou |
| ia | diphthong | jä | 家 jia |
| iA | diphthong | jɑ | 将 jiang |
| iAU | diphthong | jaʊ̯ | 小 xiao |
| ie | diphthong | je̞ | 谢 xie |
| iE | diphthong | jɛ | 先 xian |
| iU | diphthong | jʊ | 穹 qiong |
| i@U | diphthong | joʊ̯ | 袖 xiu |
| y{ | diphthong | ɥæ | 元 yuan |
| yE | diphthong | ɥɛ | 学 xue |
| ua | diphthong | wä | 花 hua |
| uA | diphthong | wɑ | 黄 huang |
| u@ | diphthong | wə | 顺 shun |
| ue | diphthong | we | 对 dui |
| uo | diphthong | wo | 多 duo |
| :\i | coda | ɪ̯ | 还 hai |
| r\` | coda | ɹ̩ | 而 er |
| :n | coda | n | 岸 an |
| N | coda | ŋ | 从 cong |
| p | stop | p | 并 bing |
| ph | stop | pʰ | 平 ping |
| t | stop | t | 带 dai |
| th | stop | tʰ | 同 tong |
| k | stop | k | 给 gei |
| kh | stop | kʰ | 开 kai |
| ts\ | affricate | tɕ | 几 ji |
| ts\h | fricative* | tɕʰ | 七 qi (*listed as fricative in file) |
| ts | affricate | ts | 子 zi |
| tsh | affricate | tsʰ | 从 cong |
| ts` | affricate | ʈʂ | 只 zhi |
| ts`h | affricate | ʈʂʰ | 尘 chen |
| x | aspirate | x~h | 好 hao |
| f | fricative | f | 风 feng |
| s | fricative | s | 三 san |
| s` | fricative | ʂ | 是 shi |
| s\ | fricative | ɕ | 星 xing |
| m | nasal | m | 吗 ma |
| n | nasal | n | 女 nv |
| l | liquid | l | 来 lai |
| z` | semivowel | ɻ | 日 ri |
| w | semivowel | w | 网 wang |
| j | semivowel | j | 用 yong |
| pau / sil / cl / br | specials | – | |

### 2.4 Cantonese (Yue) — X-SAMPA (`cantonese-xsampa-phones.txt`, 46 entries)

| Symbol | Category | IPA | Jyutping example |
|---|---|---|---|
| a | vowel | a | 责 zaak |
| 6 | vowel | ɐ | 周 zau |
| E | vowel | ɛ | 些 se |
| e | vowel | e | 伾 pei |
| i | vowel | i | 兒 ji |
| I | vowel | ɪ | 升 sing |
| O | vowel | ɔ | 开 hoi |
| o | vowel | o | 數 sou |
| u | vowel | u | 潰 kui |
| U | vowel | ʊ | 用 jung |
| 9 | vowel | œ | 约 joek |
| 8 | vowel | ɵ | 摔 seot |
| y | vowel | y | 雪 syut |
| m= | vowel | m̩ | 唔 m |
| N= | vowel | ŋ̍ | 五 ng |
| w | semivowel | w | 泳 wing |
| j | semivowel | j | 一 jat |
| p | stop | p | 不 bat |
| ph | stop | pʰ | 伾 pei |
| t | stop | t | 代 doi |
| th | stop | tʰ | 秃 tuk |
| k | stop | k | 九 gau |
| kh | stop | kʰ | 期 kei |
| kw | stop | kʷ | 瓜 gwaa |
| kwh | stop | kʷʰ | 夸 kwaa |
| ts | affricate | ts | 自 zi |
| tsh | affricate | tsʰ | 次 ci |
| f | fricative | f | 风 fung |
| h | fricative | h | 可 ho |
| s | fricative | s | 雪 syut |
| l | liquid | l | 哩 le |
| m | nasal | m | 茗 ming |
| n | nasal | n | 年 nin |
| N | nasal/coda | ŋ | 外 ngoi / 风 fung |
| :i | coda | i~y | 女 neoi |
| :u | coda | u | 好 hou |
| :m | coda | m | 闪 sim |
| :n | coda | n | 新 san |
| :p_} | coda | p̚ | 汁 zap |
| :t_} | coda | t̚ | 雪 syut |
| :k_} | coda | k̚ | 责 zaak |
| pau / sil / cl / br | specials | – | |

### 2.5 Spanish — X-SAMPA (`spanish-xsampa-phones.txt`, 30 entries)

| Symbol | Category | IPA | Example |
|---|---|---|---|
| a | vowel | ä | paz |
| e | vowel | e̞ | que |
| i | vowel | i | sin |
| o | vowel | o̞ | voz |
| u | vowel | u | uno |
| I | semivowel | j~i̯ | hoy |
| U | semivowel | w~u̯ | aula |
| y | semivowel | ʝ | ayuno |
| ll | semivowel | ʎ | lluvia |
| b | stop | b | vidrio |
| B | stop | β~β̞ | obtuso (allophone) |
| d | stop | d̪ | día |
| D | stop | ð~ð̞ | cada (allophone) |
| g | stop | ɡ | gato |
| k | stop | k | cada |
| p | stop | p | por |
| t | stop | t̪ | tarde |
| l | liquid | l | lona |
| rr | liquid | r | ratón (trill) |
| r | liquid | ɾ | tener (tap) |
| m | nasal | m | música |
| n | nasal | n | o |
| N | nasal | ŋ | cinco |
| J | nasal | ɲ | año |
| f | fricative | f | foto |
| s | fricative | s | sol |
| C | fricative | θ | canción (Castilian) |
| sh | fricative | ʃ | Xela |
| x | fricative | x | jamón |
| ch | affricate | tʃ | chica |
| pau / sil / cl / br | specials | – | |

### 2.6 Korean — X-SAMPA (`korean-xsampa-phones.txt`, 33 entries; new in SV2)

Canonical symbols verified against `korean-xsampa-dict.txt` G2P:

| Symbol | Category | IPA | Hangul / notes |
|---|---|---|---|
| 6 | vowel | ɐ | ㅏ (a) |
| e_o | vowel | e̞ | ㅔ/ㅐ (e/ae) |
| i | vowel | i | ㅣ |
| M | vowel | ɯ | ㅡ (eu) |
| o | vowel | o | ㅗ |
| u | vowel | u | ㅜ |
| V | vowel | ʌ | ㅓ (eo) |
| j | semivowel | j | y-glide (ㅑㅕㅛㅠ…) |
| w | semivowel | w | w-glide (ㅘㅝ…) |
| M_ | semivowel | ɰ | ㅢ (ui) glide |
| 4 | liquid | ɾ | ㄹ onset (flap) |
| l | liquid | l | ㄹ coda [l] |
| b | stop | p~b | ㅂ lenis (바→b) |
| p | stop | p / pʰ | ㅍ aspirated AND lenis coda (파→p) |
| p_t | stop | p̚ | ㅃ tense / ㅂ unreleased coda (dict: pp→p_t) |
| d | stop | t~d | ㄷ lenis |
| t | stop | t / tʰ | ㅌ aspirated (타→t) |
| t_t | stop | t̚ | ㄸ tense / ㄷ unreleased coda (dict: tt→t_t) |
| g | stop | k~ɡ | ㄱ lenis |
| k | stop | k / kʰ | ㅋ aspirated (카→k) |
| k_t | stop | k̚ | ㄲ tense / ㄱ unreleased coda (dict: kk→k_t) |
| dz\ | affricate | ʨ~dʑ | ㅈ lenis |
| ts\_h | affricate | ʨʰ | ㅊ aspirated |
| ts\h | affricate | t͈ɕ | ㅉ tense (dict: jj→ts\h) |
| s | fricative | s, ɕ | ㅅ |
| s_t | fricative | s͈, ɕ͈ | ㅆ tense |
| h | fricative | h~ɦ / ç / ɸ / x | ㅎ (allophonic: ç before i/j, ɸ before u/w, x before eu) |
| m | nasal | m | ㅁ |
| n | nasal | n | ㄴ |
| N | coda | ŋ | ㅇ coda |
| cl | stop | ʔ | glottal stop |
| pau / sil | silence | – | (no `br` entry in this file) |

Note: SynthV Korean does **not** use distinct `ph/th/kh` aspirated symbols — aspiration is folded into plain `p/t/k`; fortis/tense series use `_t` (unreleased) suffixed symbols. Slidingwall's community table lists input aliases `pp/tt/kk/jj` which the official dictionary normalizes to `p_t/t_t/k_t/ts\h`.

### 2.7 French / German / Brazilian Portuguese (SV2 2.3.0 Technical Preview — experimental)

- **No official published inventory yet.** Dreamtonics states the "phoneme set and notation system may not be optimal… subject to ongoing refinement and we do not guarantee phoneme compatibility between this technical preview and the final release."
- Community screenshots of the editor show an X-SAMPA-style notation with nasal-vowel markers using the `_~` diacritic: e.g. `E_~` [ɛ̃], `O_~` [ɔ̃], plus `R` for French uvular [ʁ]. Forum reports note liaison handling, final-letter mute rules, and é/è quality issues.
- Practical consequence: until documented, treat FR/DE/PT as unstable targets; the Spanish/English/Mandarin approximation routes below remain the reliable path.

---

## 3. How Cross-Language Phoneme Mapping Works in SynthV

### 3.1 Official mechanism (inside SynthV)
1. **Lyrics → phonemes (G2P)**: each language has its own grapheme-to-phoneme pipeline backed by `clf-data` dictionaries/models (`cmudict-07b.txt` for English; tokenizer + edict + kanji model for Japanese; Cedict for Mandarin/Cantonese; `korean-dict.txt` + jamo converter for Korean).
2. **Manual phoneme override**: any note's phonemes can be edited directly ("Convert to Phonemes" or green-text editing). Invalid symbols for the current language are rejected/skipped.
3. **User dictionaries**: JSON word→phoneme maps under `Documents\Dreamtonics\Synthesizer V Studio\dicts\<lang>-<notation>\`. Dictionaries can be copied across language folders to work with cross-lingual voices.
4. **Cross-lingual synthesis**: AI voices get access to *every supported language's phoneme inventory* via a per-note/per-track language setting. Crucially, **SynthV performs no automatic IPA-level conversion between languages** — it simply synthesizes from the target language's own phoneme set (with a native accent). To sing an unsupported language you must supply phonemes manually/dictionary-driven, choosing approximations from whichever supported inventory you select.
5. **Timing**: per-phoneme duration sliders, phoneme strength, alternate phonemes (AI), expression groups (Standard).

### 3.2 Community approach — `synthv_translator` (reference project, MIT, honki-bobo)
Pipeline: `text → eSpeak NG (IPA) → mapping JSON → tagged SynthV phoneme sequence → inserter script`
- Text is syllabified (pyphen), phonemized to IPA (eSpeak NG), then each IPA symbol is mapped through a per-language JSON file (`mappings/{de,fr,it,pt,ru}.json`) containing:
  - `vowels_orth` — orthographic vowels for syllabification
  - `ipa_process` — regex normalization of eSpeak output (e.g. `ɾ|r → ʁ` in coda)
  - `phoneme_map` — `IPA symbol → [{lang, ph, weight}, …]` alternatives across english/spanish/japanese/mandarin/cantonese/korean
  - `word_prefs` / `syl_prefs` — manual overrides per word/syllable
- An optimizer picks alternatives to **minimize language switches within syllables** (position-based + custom weights); output looks like `<spanish> d i s - <english> ay n`.
- `synthv_translator_inserter.js` pastes results into selected notes, auto-setting language overrides and splitting notes when a syllable mixes languages; `generate_phoneme_inventory.py` extracts the authoritative inventory from a local install into `sv_phoneme_inventory.json` (used to validate mappings).
- Key insight: **Spanish is usually the best "Latin vowel" host** (pure a e i o u), English hosts ʃ ʒ θ ð ŋ ɹ and central vowels, Japanese hosts palatalized Cj series and tɕ/dʑ/ts/ç, Mandarin/Cantonese host y ɥ ɨ ɤ ɵ œ and retroflexes.

### 3.3 This project's approach — `svphoneme.dll` injection
- DLL (MinHook) hooks SynthV's phoneme parsing; `dll\phoneme_map.cpp` holds per-language tables and converts source→target phonemes through an internal pivot code (its "IPA" fields like `Tc`, `Sh`, `Eh` are internal codes, **not** real IPA).
- Ships 13 tables: English, Japanese, Chinese(Mandarin), Cantonese, Spanish, Korean, Italian, French, German, Portuguese, Russian, Hindi, Arabic. ⚠️ Only the first six correspond to real SynthV inventories; the Italian/French/German/Portuguese/Russian/Hindi/Arabic tables are **project-invented romanizations** (targets for CLF-swapped pseudo-languages), not SynthV-native sets.
- `modified_clf\*-phones.txt` files rewrite the category labels of the stock CLF so the engine accepts foreign symbols under a renamed language; `mapping_reference.txt` documents the ARPAbet→Japanese index mapping used for the swap.

---

## 4. Community Resources & Tools

| Resource | What it provides |
|---|---|
| **Dreamtonics official Phoneme Reference** — dreamtonics.com/svstudio-resources | Interactive per-language charts with audio examples (EN/JA/ZH/YUE/ES/KO) |
| **Official `*-phones.txt`** in `<install>\clf-data\` | Ground-truth machine-readable inventories (what this report used) |
| **manual.synthv.info/phonemes** & **synthv.info/phonemes** | Quick-reference lists incl. TiredBee's chart; unofficial manual (archived) |
| **slidingwall.github.io/synthv-dictionaries** | Phoneme tables with IPA + cross-language comparison columns (MAN/ARP/RMJ/KOR/YUE/ESP/MNA); interlingual user dictionaries; dictionary converter tool |
| **github.com/TiredPcholka/Synthesizer-V-Studio-Phoneme-Reference-Sheet** | Printable visual phoneme reference sheet |
| **github.com/honki-bobo/synthv_translator** | eSpeak→SynthV translator + mapping wizard + SV inserter script (local copy in `reference\`) |
| **github.com/latticenail/korean-dicts-synthv** | Pre-SV2 Korean pronunciation dictionaries (ANY2KOR etc.) mapping EN/JPN/MAN/CAN/SPA phonemes to Korean-sounding sequences |
| **phonecodes (PyPI)** / **ipa (R)** / SSF22 **lexconvert** | Generic IPA ↔ X-SAMPA ↔ ARPABET converters — useful building blocks for generating SynthV mappings |
| **"To Language Phoneme" script** (VI-Control forum) | SynthV user script for customizable per-language phoneme insertion |
| **forum.dreamtonics.com** | Official forum; 2.3.0tp thread documents FR/DE/PT experimental behavior and known defects |

---

## 5. Unsupported Languages That Can Be Approximated (and how)

General rule: sounds exist only if some supported inventory has them. Vowel-pure languages map beautifully; languages needing tones, length contrasts, or exotic consonants need workarounds.

**Excellent fits**
- **Italian** → Spanish set almost 1:1 (a e i o u; p t k b d g f v s m n l r; ʃ→sh, tʃ→ch, ɲ→J/ny, ʎ→ll, ts→ts, dz→d z). Gemination via phoneme timing.
- **Portuguese** → Spanish + English: nasals ã ẽ ĩ õ ũ → `V n/N` sequences (or FR `_~` once stable); ʎ→ll; ʁ→rr/r/hh; ɨ→ih/i.
- **French** → Spanish base + English sh/zh/ng + Mandarin `y`/`yE`/Cantonese `9`/`8` for y ø œ; nasal vowels → vowel + `n`/`N` (or native `E_~ O_~` in 2.3.0tp); ʁ→english r / spanish rr.
- **German** → Spanish/English base; ç→japanese `hy`; x→spanish `x`; pf→`p f`; ʏ→ih; ø/œ→mandarin `yE`/`y{`; ɐ→ax; long vowels via duration.

**Good fits**
- **Russian** → Spanish + English + Japanese: ʂ ʐ→sh/zh, tɕ dʑ→japanese ch/j, ts→ts, ɨ→i, palatalization lost (or approximate with C+y), x→hh/x, ɣ→g.
- **Polish/Czech/Slovak** → ɕ ʑ→sh-ish, nasal vowels ɛ̃ ɔ̃→e n/o N, lˠ→l+w, ř→approximate r/rr.
- **Hindi/Urdu** → English + Spanish + Mandarin: dental vs retroflex collapses (t̪ ʈ→t; ɖ→d), aspiration via `C h` sequences (ph th kh bh dh gh), ə→ax, ɔ→ao, ɽ→dx/r.
- **Arabic** → English th/dh cover θ ð; x ɣ→spanish x / g; q→k (or k+cl); pharyngeals ħ ʕ→h / vowel-glide approximations; emphatics S D T Z→plain s d t z (lost).
- **Turkish** → ɯ→M (Korean!) or japanese u; ʒ→zh; ɣ→g/h; vowel length via timing.
- **Vietnamese** → Mandarin+Cantonese cover most segments (including ɨ ɤ ɯ-style vowels and unreleased codas `-p -t -k` via cantonese `:p_}` etc.), but **tones must be drawn manually** with pitch curves.

**Hard / impossible without hacks**
- Tonal languages beyond tone-numbered Mandarin/Cantonese systems (pitch automation required).
- True length contrast (partially emulated by stretching phoneme durations or doubling vowels).
- Clicks, ejectives, implosives, breathy-voiced stops (no inventory support; `cl+C` or `C+h` crude substitutes).
- Distinct retroflex vowels/consonants beyond Mandarin's ʈʂ ʂ ɻ series.

---

## 6. Practical Mapping Cheat-Sheet (IPA → best SynthV host)

| IPA | Best host(s) | Symbol(s) |
|---|---|---|
| ä a ɑ | ES/EN | `a` / `aa` |
| ɛ e e̞ | ES/EN | `e` / `eh` |
| i ɪ | ES/EN/JA | `i` / `iy` `ih` |
| o ɔ | ES/EN | `o` / `ao` |
| u ʊ | ES/EN/JA | `u` / `uw` `uh` |
| y ɥ | MAN/CAN | `y`, `y{`, `yE` |
| ø œ | CAN/MAN | `9`, `8`, `yE`, `y{` |
| ə ɐ | EN | `ax` |
| ɤ ɨ ɨ˞ | MAN | `7`, `i\`, `` i` `` |
| ɯ | KOR/JA | `M` / `u` |
| ʃ ʒ | EN | `sh` `zh` |
| tʃ dʒ | EN/JA | `ch` `jh` / `ch` `j` |
| θ ð | EN | `th` `dh` |
| ŋ | EN/CAN | `ng` / `N` |
| ɲ ʎ | ES | `J` `ll` |
| ɾ r ɹ | ES/EN/KOR | `r` `rr` / `r` / `4` `l` |
| ʁ | EN/ES | `r` / `rr` |
| x ç | ES/JA | `x` / `hy` |
| tɕ dʑ ts | JA/KOR | `ch` `j` `ts` / `ts\_h` `dz\` `ts\h` |
| ʈʂ ʂ ʐ ɻ | MAN | `ts`` `ts`h` `s`` `z`` |
| ʔ | all | `cl` (EN also `q`) |
| p̚ t̚ k̚ | KOR/CAN | `p_t t_t k_t` / `:p_} :t_} :k_}` |

---

## 7. Open Issues / Caveats

1. FR/DE/PT phoneme lists are **unstable** (technical preview); re-extract `*-phones.txt` after each update — new language files will appear in `clf-data` when finalized.
2. SynthV's X-SAMPA dialect deviates from strict X-SAMPA (e.g. `ts\h` aspiration suffix without underscore, `{` = æ, `7` = ɤ, digit vowels `6`/`8`/`9`, `:` length prefix instead of suffix, `_}` no-audible-release suffix, `=` syllabic suffix). Always validate against the installed `*-phones.txt`, never against generic X-SAMPA tables.
3. The local `dll\phoneme_map.cpp` tables for IT/FR/DE/PT/RU/HI/AR are invented approximations, and its Korean table (romaja-style `gg/dd/ss`) does **not** match the real SV2 Korean X-SAMPA set — worth updating to §2.6 if the injector will target real Korean.
4. `br` exists in all files except `korean-xsampa-phones.txt` (breath still works globally via AI engine).
