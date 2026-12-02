"""
Converts Japanese text to modified-Hepburn romaji
"""
from .tokenize_jp import _segment

# --- Kana -> Hepburn mora tables --------------------------------------------

MORA2 = {  # two-character kana (yōon + loanword combinations)
    'キャ': 'kya', 'キュ': 'kyu', 'キョ': 'kyo',
    'ギャ': 'gya', 'ギュ': 'gyu', 'ギョ': 'gyo',
    'シャ': 'sha', 'シュ': 'shu', 'ショ': 'sho',
    'ジャ': 'ja', 'ジュ': 'ju', 'ジョ': 'jo',
    'チャ': 'cha', 'チュ': 'chu', 'チョ': 'cho',
    'ヂャ': 'ja', 'ヂュ': 'ju', 'ヂョ': 'jo',
    'ニャ': 'nya', 'ニュ': 'nyu', 'ニョ': 'nyo',
    'ヒャ': 'hya', 'ヒュ': 'hyu', 'ヒョ': 'hyo',
    'ビャ': 'bya', 'ビュ': 'byu', 'ビョ': 'byo',
    'ピャ': 'pya', 'ピュ': 'pyu', 'ピョ': 'pyo',
    'ミャ': 'mya', 'ミュ': 'myu', 'ミョ': 'myo',
    'リャ': 'rya', 'リュ': 'ryu', 'リョ': 'ryo',
    'ティ': 'ti', 'ディ': 'di', 'トゥ': 'tu', 'ドゥ': 'du',
    'ファ': 'fa', 'フィ': 'fi', 'フェ': 'fe', 'フォ': 'fo',
    'ウィ': 'wi', 'ウェ': 'we', 'ウォ': 'wo',
    'ヴァ': 'va', 'ヴィ': 'vi', 'ヴェ': 've', 'ヴォ': 'vo',
    'チェ': 'che', 'ジェ': 'je', 'シェ': 'she',
    'ツァ': 'tsa', 'ツェ': 'tse', 'ツォ': 'tso',
}

MORA1 = {  # single-character kana
    'ア': 'a', 'イ': 'i', 'ウ': 'u', 'エ': 'e', 'オ': 'o',
    'カ': 'ka', 'キ': 'ki', 'ク': 'ku', 'ケ': 'ke', 'コ': 'ko',
    'ガ': 'ga', 'ギ': 'gi', 'グ': 'gu', 'ゲ': 'ge', 'ゴ': 'go',
    'サ': 'sa', 'シ': 'shi', 'ス': 'su', 'セ': 'se', 'ソ': 'so',
    'ザ': 'za', 'ジ': 'ji', 'ズ': 'zu', 'ゼ': 'ze', 'ゾ': 'zo',
    'タ': 'ta', 'チ': 'chi', 'ツ': 'tsu', 'テ': 'te', 'ト': 'to',
    'ダ': 'da', 'ヂ': 'ji', 'ヅ': 'zu', 'デ': 'de', 'ド': 'do',
    'ナ': 'na', 'ニ': 'ni', 'ヌ': 'nu', 'ネ': 'ne', 'ノ': 'no',
    'ハ': 'ha', 'ヒ': 'hi', 'フ': 'fu', 'ヘ': 'he', 'ホ': 'ho',
    'バ': 'ba', 'ビ': 'bi', 'ブ': 'bu', 'ベ': 'be', 'ボ': 'bo',
    'パ': 'pa', 'ピ': 'pi', 'プ': 'pu', 'ペ': 'pe', 'ポ': 'po',
    'マ': 'ma', 'ミ': 'mi', 'ム': 'mu', 'メ': 'me', 'モ': 'mo',
    'ヤ': 'ya', 'ユ': 'yu', 'ヨ': 'yo',
    'ラ': 'ra', 'リ': 'ri', 'ル': 'ru', 'レ': 're', 'ロ': 'ro',
    'ワ': 'wa', 'ヲ': 'o', 'ヴ': 'vu',
}

# Family-relation kanji have a different reading standing alone (haha,
# chichi, ani, ane) than inside the honorific address form o-<kanji>-san
# (kaa, tō, nii, nē). MeCab/UniDic always reads the kanji 母/父/兄/姉 with
# its standard standalone reading, even inside お母さん -- so this is
# overridden explicitly, by surface text.
KINSHIP_OVERRIDES = {
    'お母': 'okā', 'お父': 'otō', 'お兄': 'onii', 'お姉': 'onē',
    '兄': 'nii', '姉': 'nē', '父': 'tō', '母': 'kā',
    # Combined kinship-root + suffix blocks (see KINSHIP_SUFFIX_ROOTS in
    # tokenize_jp.py): the whole thing is one merged surface chunk, so
    # it needs its own entries rather than being built from the parts.
    '兄さん': 'niisan', '兄ちゃん': 'niichan', '兄様': 'niisama', '兄君': 'niikun',
    '姉さん': 'nēsan', '姉ちゃん': 'nēchan', '姉様': 'nēsama', '姉君': 'nēkun',
    '父さん': 'tōsan', '父ちゃん': 'tōchan', '父様': 'tōsama',
    '母さん': 'kāsan', '母ちゃん': 'kāchan', '母様': 'kāsama',
    # Same combined blocks, but with the お-prefix also merged in (from
    # tokenize_jp's is_prefixed_kinship: NAME + お + kinship root +
    # suffix, e.g. 花子お兄さん -> one chunk "お兄さん").
    'お兄さん': 'oniisan', 'お兄ちゃん': 'oniichan', 'お兄様': 'oniisama', 'お兄君': 'oniikun',
    'お姉さん': 'onēsan', 'お姉ちゃん': 'onēchan', 'お姉様': 'onēsama', 'お姉君': 'onēkun',
    'お父さん': 'otōsan', 'お父ちゃん': 'otōchan', 'お父様': 'otōsama',
    'お母さん': 'okāsan', 'お母ちゃん': 'okāchan', 'お母様': 'okāsama',
    # おっちゃん: the general sokuon+ch rule would give "otchan" (matching
    # kotchi-style Hepburn), but "occhan" is the more common casual
    # spelling for this specific word.
    'おっちゃん': 'occhan',
}

# Whole words whose pronunciation differs from a literal reading of their
# kana spelling (here: is a leftover of は as topic particle inside a
# fixed greeting, pronounced "wa" rather than "ha").
FIXED_READINGS = {
    'こんにちは': 'konnichiwa',
    'こんばんは': 'konbanwa',
}

# Japanese punctuation/symbols -> ASCII-ish equivalent for the romanized
# output. Also used as the fallback whenever a kana character isn't a
# recognized mora (i.e. it's punctuation MeCab gave no reading for).
PUNCT_MAP = {'。': '.', '、': ',', '「': '"', '」': '"', '『': '"', '』': '"',
             '！': '!', '？': '?', '（': '(', '）': ')', '…': '...',
             '—': '—', '―': '—', '－': '-'}


PUNCT_CHARS = set(PUNCT_MAP) | {'!', '?'}


def _strip_edge_punct(surface: str, kana: str):
    """Split off leading/trailing punctuation that _segment() attaches
    directly to a word tuple, so override lookups (FIXED_READINGS etc.)
    and kana_to_romaji() only see the actual word content. Safe because
    _segment()'s kana fallback for a punctuation-only token is its own raw
    surface character, so surface and kana stay aligned in the punctuation
    region."""
    lead = ''
    while surface and surface[0] in PUNCT_CHARS:
        lead += surface[0]
        surface, kana = surface[1:], kana[1:]
    trail = ''
    while surface and surface[-1] in PUNCT_CHARS:
        trail = surface[-1] + trail
        surface, kana = surface[:-1], kana[:-1]
    return lead, surface, kana, trail


def kana_to_romaji(kana: str) -> str:
    """Convert a plain kana string (katakana) to modified-Hepburn romaji."""
    # Step 1: split into morae
    morae = []  # list of (romaji, vowel); 'LONG'/'SOKUON'/('n','n') are special
    i, n = 0, len(kana)
    while i < n:
        ch = kana[i]
        if ch == 'ー':
            morae.append(('LONG', None)); i += 1; continue
        if ch == 'ッ':
            morae.append(('SOKUON', None)); i += 1; continue
        if ch == 'ン':
            morae.append(('n', 'n')); i += 1; continue
        two = kana[i:i + 2]
        if two in MORA2:
            r = MORA2[two]; morae.append((r, r[-1])); i += 2; continue
        one = kana[i]
        if one in MORA1:
            r = MORA1[one]; morae.append((r, r[-1])); i += 1; continue
        # not a recognized mora: punctuation/symbol -> map or pass through
        morae.append((PUNCT_MAP.get(ch, ch), None)); i += 1

    # Step 2: resolve SOKUON (doubles the next mora's starting consonant)
    resolved = []
    idx = 0
    while idx < len(morae):
        r, v = morae[idx]
        if r == 'SOKUON':
            nxt = morae[idx + 1][0] if idx + 1 < len(morae) else ''
            if nxt.startswith('ch'):
                resolved.append(('t', None))  # っち -> tchi
            elif nxt and nxt[0] not in 'aiueon':
                resolved.append((nxt[0], None))  # double the consonant
            else:
                # No following consonant (word/utterance-final ッ, e.g. a
                # dramatic cutoff): mark with an apostrophe instead of
                # silently dropping it.
                resolved.append(("'", None))
            idx += 1
            continue
        resolved.append((r, v))
        idx += 1

    # Step 3: merge long vowels (macron), the -i+i exception, おう -> ō
    out = []
    idx = 0
    N = len(resolved)
    while idx < N:
        r, v = resolved[idx]
        if r == 'LONG':
            if out and out[-1][1]:
                prev_r, prev_v = out.pop()
                macron = {'a': 'ā', 'i': 'ī', 'u': 'ū', 'e': 'ē', 'o': 'ō'}[prev_v]
                out.append((prev_r[:-1] + macron, prev_v))
            idx += 1
            continue
        if r == 'n':
            nxt_r = resolved[idx + 1][0] if idx + 1 < N else ''
            needs_apostrophe = bool(nxt_r) and (nxt_r[0] in 'aiueoy')
            out.append(('n' + ("'" if needs_apostrophe else ''), None))
            idx += 1
            continue
        if out and out[-1][1] and v and r in ('a', 'i', 'u', 'e', 'o'):
            prev_r, prev_v = out[-1]
            merge = None
            if prev_v == v and prev_v != 'i':           # aa,uu,ee,oo -> macron
                merge = 'ā' if v == 'a' else 'ū' if v == 'u' else 'ē' if v == 'e' else 'ō'
            elif prev_v == 'o' and v == 'u' and r == 'u':  # おう -> ō
                merge = 'ō'
            if merge:
                out[-1] = (prev_r[:-1] + merge, prev_v)
                idx += 1
                continue
        out.append((r, v))
        idx += 1

    return ''.join(r for r, _ in out)


def _romanize_part(surface_part: str, kana_part: str) -> str:
    """Romanize one hyphen-free sub-part of a word, given both its surface
    text and its kana reading from _segment(). Checks the curated
    surface-based override tables first, since those cover cases where
    even full-sentence tagging still gives the wrong reading."""
    if surface_part in FIXED_READINGS:
        return FIXED_READINGS[surface_part]
    if surface_part in KINSHIP_OVERRIDES:
        return KINSHIP_OVERRIDES[surface_part]
    return kana_to_romaji(kana_part)


def romanize_line(text: str) -> str:
    """Convert `text` to modified-Hepburn romaji, reusing the exact same
    word and suffix boundaries as tokenize_jp.tokenize_line()."""
    words = []
    for surface, kana in _segment(text):
        lead, surface, kana, trail = _strip_edge_punct(surface, kana)
        s_parts = surface.split('-')
        k_parts = kana.split('-')
        romaji_bits = [_romanize_part(s, k) for s, k in zip(s_parts, k_parts)]
        core = '-'.join(b for b in romaji_bits if b)
        lead_r = ''.join(PUNCT_MAP.get(c, c) for c in lead)
        trail_r = ''.join(PUNCT_MAP.get(c, c) for c in trail)
        words.append(lead_r + core + trail_r)
    return ' '.join(w for w in words if w)


def romanize_batch(lines: list) -> list:
    """Apply romanize_line() to a list of strings, returning a list of
    results in the same order."""
    return [romanize_line(t) for t in lines]