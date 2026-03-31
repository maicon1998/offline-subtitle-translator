# Offline Subtitle Translator

Translate subtitle files (SRT, ASS, SSA, VTT and more) **offline** using [Argos Translate](https://github.com/argosopentech/argos-translate).
All translations happen on your machine – no data leaves your computer.

---

## Features

- **Offline translation** - language models are downloaded once, then used locally.
- **Preserves ASS/SSA formatting** – inline styles like `{\i1}`, `{\pos}`, colors and karaoke effects remain intact.
- **Multi-format support** - reads and writes `.srt`, `.ass`, `.ssa`, `.vtt`, `.sub`, `.txt`, `.ttml`, `.sami`, `.smi`, `.json` see: [pysubs2 supported formats](https://pysubs2.readthedocs.io/en/latest/supported-formats.html).
- **Convert between subtitle formats** – load `.ass` and save as `.srt` to strip styling, or keep `.ass` to preserve it.
- **49 languages** - full list available via `python main.py codes` or [Argos Translate package index](https://www.argosopentech.com/argospm/index/).
- **Automatic output naming** – if you don’t specify an output file, it creates `{original_name}_translated{ext}`.

---

## Prerequisites

- **Python 3.8 - 3.13** (Python 3.14 is not yet supported due to [Pydantic V1 incompatibility](https://github.com/argosopentech/argos-translate/issues/501))

---

## Installation

```bash
# clone the repository
git clone https://github.com/maicon1998/offline-subtitle-translator.git
cd offline-subtitle-translator

# install dependencies
pip install -r requirements.txt
```

---

## Usage

```python
# List supported languages
python main.py codes

# Translate subtitles
python main.py translate -i movie.srt -s fr -t en

# With custom output file
python main.py translate -i movie.srt -s fr -t en -o french_to_english_sub.srt

# Convert and translate into a different format
python main.py translate -i movie.ass -s fr -t en -o movie.srt
```

- `-i` / `--input`: input subtitle file
- `-s` / `--source `: source language code
- `-t` / `--target`: target language code
- `-o` / `--output`: output subtitle file

---

## Running the tests

```python
# Specific file
pytest tests/test_supported_languages.py -v

# All files
pytest tests/
```

---

## Requirements

The main dependencies are listed in requirements.txt:

- argostranslate==1.11.0
- pysubs2==1.8.0
- prettytable==3.17.0
- tqdm==4.67.3
- pytest==9.0.2
- pytest-mock==3.15.1
