# japanese-romaji-converter

A Japanese text to modified-Hepburn romaji converter. It features two modules "tokenize_jp" and "romanize_jp".

**tokenize_jp (Japanese subtitle word segmentation):**
Single-pass MeCab tagging that inserts spaces between words and hyphenates honorific suffixes, while leaving the rest of the original Japanese script unchanged.

**romanize_jp:**
Converts Japanese text to modified-Hepburn romaji using the segmentation that **tokenize_jp** delivers

## Requirements

- Python 3.12 or newer
- fugashi
- unidic or unidic-lite

## Installation

```bash
git clone https://github.com/jonasfocken/japanese-romaji-converter.git
cd japanese-romaji-converter

python -m venv .venv
.venv\Scripts\activate

# Defaut install with unidic-lite
pip install -e ".[lite]"

# Install with unidic
pip install -e ".[full]"
python -m unidic download
```

## Usage

### tokenize_jp

```bash
from japanese_romaji_converter.tokenize_jp import tokenize_line, tokenize_batch

# Single line
tokenize_line("今日はいい天気ですね。")
# "今日 は いい 天気 です ね。"

# List of lines
tokenize_batch(["田中さん、こんにちは。", "今日はいい天気ですね。", "学校へ行きます。"])
# ["田中-さん、 こんにちは。", "今日 は いい 天気 です ね。", "学校 へ 行きます。"]
```

### romanize_jp

```bash
from from japanese_romaji_converter.romanize_jp import romanize_line, romanize_batch

# Single line
romanize_line("田中さん、こんにちは。")
# "tanaka-san, konnichiwa."

# List of lines
romanize_batch(["田中さん、こんにちは。", "今日はいい天気ですね。", "学校へ行きます。"])
# ["tanaka-san, konnichiwa.", "kyō wa ii tenki desu ne.", "gakkō e ikimasu."]
```

## Tests

You can use the **tests** in the tests directory to check if the modules are correctly installed.

- test_romanize_jp.py for romanize_jp
- test_tokenize_jp.py for tokenize_jp