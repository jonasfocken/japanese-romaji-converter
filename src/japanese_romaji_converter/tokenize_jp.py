"""
Japanese subtitle word segmentation: single-pass MeCab tagging that inserts
spaces between words and hyphenates honorific suffixes, while leaving the
original Japanese script fully unchanged.

This module also exposes `_segment()`, a shared single-pass tokenizer that
romanize_jp.py builds on directly (instead of re-tagging each word chunk
in isolation).
"""
import fugashi

tagger = fugashi.Tagger()  # uses whichever dictionary is installed
                           # (unidic or unidic-lite), named-field access

TE_FORM = ('て', 'で')

# Titles that unidic tags as a plain noun (not a suffix) but that function
# as an honorific suffix when directly attached to a preceding person name.
HONORIFIC_TITLES = {
    '先生', '様', '先輩', '殿', '社長', '部長', '課長', '会長', '主任',
    '教授', '博士', '陛下', '閣下', '殿下',
}
# Suffix-tagged words that are grammatical/derivational, not honorific
# (plural markers, "-like", "-ization" etc.) -- these attach WITHOUT a
# hyphen.
NON_HONORIFIC_SUFFIXES = {'たち', '達', '中', '的', '化', '性', '感', '風', '流'}
# Kinship terms that unidic tags as a plain noun, but that function as the
# root of a combined honorific suffix when directly attached to a name and
# followed by さん/ちゃん/くん/様 (e.g. 蘭姉ちゃん -> "Ran-neechan", not
# "Rannee-chan"): the whole root+suffix combination is treated as ONE
# suffix block with a single hyphen in front of it.
KINSHIP_SUFFIX_ROOTS = {
    '兄', '姉', '父', '母',
    'おじ', '伯父', '叔父', 'おば', '伯母', '叔母', 'おっ',
    'ばあ', 'じい', '嬢',
}


def _token_kana(tok) -> str:
    """Kana reading to use for one token. Resolves は/へ/を particle
    pronunciation (wa/e/o) instead of their literal dictionary reading;
    falls back to the raw surface text when MeCab has no reading at all
    for this token (symbols, punctuation, unknown words)."""
    if tok.feature.pos1 == '助詞' and tok.surface in ('は', 'へ', 'を'):
        return {'は': 'ワ', 'へ': 'エ', 'を': 'オ'}[tok.surface]
    kana = tok.feature.kana
    if kana and kana != '*':
        return kana
    return tok.surface


def _segment(text: str):
    """Tag `text` once and group the tokens into word chunks, applying all
    boundary rules (suffix hyphenation, verb chains, compounds, brackets,
    punctuation...) in a single pass. Returns a list of (surface, kana)
    pairs -- one per output word, with '-' embedded in both strings at
    suffix boundaries -- so the original script and its pronunciation
    always share identical word/suffix boundaries."""
    tokens = list(tagger(text))
    n_tokens = len(tokens)
    words = []
    cur_s, cur_k = '', ''
    in_verb_chain = False
    attach_next = False
    after_kinship_root = False
    last_pos1 = last_pos2 = last_pos3 = None

    def flush():
        nonlocal cur_s, cur_k
        if cur_s:
            words.append((cur_s, cur_k))
        cur_s, cur_k = '', ''

    for i, tok in enumerate(tokens):
        surface = tok.surface
        feat = tok.feature
        pos1, pos2, pos3 = feat.pos1, feat.pos2, feat.pos3
        lemma = feat.lemma or ''
        kana = _token_kana(tok)

        is_open_bracket   = (pos1 == '補助記号' and pos2 == '括弧開')
        is_close_bracket  = (pos1 == '補助記号' and pos2 == '括弧閉')
        # Any other auxiliary symbol (punctuation, but also a standalone ッ
        # used as a glottal stop, …, — etc.) glues to the PREVIOUS word.
        is_trailing_punct = (pos1 == '補助記号' and pos2 not in ('括弧開', '括弧閉'))
        is_suffix    = (pos1 == '接尾辞')
        is_honorific_suffix = (is_suffix and surface not in NON_HONORIFIC_SUFFIXES)
        is_plain_suffix     = (is_suffix and surface in NON_HONORIFIC_SUFFIXES)
        is_aux_verb  = (pos1 == '助動詞')
        is_te        = (pos1 == '助詞' and pos2 == '接続助詞' and surface in TE_FORM)
        is_verb      = (pos1 == '動詞')
        is_prefix    = (pos1 == '接頭辞')
        is_suru      = (is_verb and lemma == '為る')
        is_honorific_title = (surface in HONORIFIC_TITLES and last_pos2 == '固有名詞')
        is_kinship_root = (surface in KINSHIP_SUFFIX_ROOTS and last_pos2 == '固有名詞')
        # お (or its kanji form 御) directly followed by a kinship root,
        # itself directly after a name (お祖母ちゃん style, e.g.
        # 花子おばあちゃん): treat the お as starting the same hyphenated
        # honorific block as a bare kinship root would. Restricted to お/御
        # specifically (not "any 接頭辞-tagged token") because unidic
        # sometimes mis-tags an unrelated character as a prefix when it
        # doesn't recognize a name as a whole (e.g. splitting a two-kanji
        # given name it doesn't know into pieces) -- treating every prefix
        # as an honorific would wrongly pull such characters into the
        # suffix block too.
        next_surface = tokens[i + 1].surface if i + 1 < n_tokens else ''
        is_prefixed_kinship = (is_prefix and surface in ('お', '御')
                                and next_surface in KINSHIP_SUFFIX_ROOTS
                                and last_pos2 == '固有名詞')
        # Family name (姓) + given name (名) back to back -> keep as TWO
        # words with a space, not merged into one compound.
        is_person_name_pair = (pos3 == '人名' and last_pos3 == '人名')
        is_noun_compound = ((pos1 == '名詞' and last_pos1 == '名詞'
                              and last_pos2 == '固有名詞'
                              and not is_honorific_title and not is_kinship_root)
                             and not is_person_name_pair)

        # punctuation that glues to the PREVIOUS word, then flushes
        if is_close_bracket or is_trailing_punct:
            if cur_s:
                cur_s += surface
                cur_k += kana
                flush()
            elif words:
                # nothing pending (e.g. a closing bracket right after a
                # punctuation mark already flushed the word) -> attach to
                # the last completed word instead of creating a stray entry
                s, k = words[-1]
                words[-1] = (s + surface, k + kana)
            else:
                words.append((surface, kana))
            in_verb_chain = False
            attach_next = False
            after_kinship_root = False
            last_pos1, last_pos2, last_pos3 = pos1, pos2, pos3
            continue

        # Whether the suffix-hyphen should be suppressed for the NEXT
        # token; defaults to False (reset) unless a branch below overrides.
        next_suppress = False

        if attach_next:
            cur_s += surface
            cur_k += kana
            next_suppress = after_kinship_root  # mid-merge (e.g. お+ばあ),
                                                 # not a new suffix decision
        elif is_kinship_root or is_prefixed_kinship:
            cur_s += '-' + surface
            cur_k += '-' + kana
            next_suppress = True
        elif (is_honorific_suffix or is_honorific_title) and after_kinship_root:
            # さん/ちゃん/くん/様 right after a kinship root (兄/姉/おば/じい/
            # ..., possibly お-prefixed) merges PLAIN into that root instead
            # of getting its own hyphen, so the combined honorific reads as
            # one suffix block: "Ran-neechan" not "Ran-nee-chan",
            # "Hanako-obaachan" not "Hanako obaa-chan".
            cur_s += surface
            cur_k += kana
        elif is_honorific_suffix or is_honorific_title:
            cur_s += '-' + surface
            cur_k += '-' + kana
        elif is_plain_suffix and cur_s:
            cur_s += surface
            cur_k += kana
        elif (is_aux_verb or is_te) and in_verb_chain:
            cur_s += surface
            cur_k += kana
        elif is_suru and last_pos3 and 'サ変' in last_pos3 and cur_s:
            cur_s += surface
            cur_k += kana
        elif is_noun_compound and cur_s:
            cur_s += surface
            cur_k += kana
        else:
            flush()
            cur_s, cur_k = surface, kana

        after_kinship_root = next_suppress
        attach_next = is_open_bracket or is_prefix
        if is_suffix or is_honorific_title:
            in_verb_chain = False
        elif is_aux_verb or is_te or is_verb:
            in_verb_chain = True
        else:
            in_verb_chain = False

        last_pos1, last_pos2, last_pos3 = pos1, pos2, pos3

    flush()
    return words


def tokenize_line(text: str) -> str:
    """Insert spaces between words and hyphenate honorific suffixes, while
    keeping the original Japanese script fully intact."""
    return ' '.join(surface for surface, _kana in _segment(text))


def tokenize_batch(lines: list) -> list:
    """Apply tokenize_line() to a list of strings, returning a list of
    results in the same order."""
    return [tokenize_line(t) for t in lines]