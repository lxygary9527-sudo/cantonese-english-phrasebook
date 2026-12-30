# Cantonese-English Daily Phrasebook

A small open-source phrasebook and command-line practice tool for Cantonese
speakers who want to speak everyday English with confidence — in Hong Kong,
Macau, and while travelling.

> 粤语使用者日常英语口语练习工具：咖啡店、交通、酒店、机场、购物、
> 问路、餐厅、紧急情况、银行、圣诞、新年，11 个场景、88 句高频短句，每句都有粤语、
> 普通话对照和用法提示。

## Why this exists

Many Cantonese speakers can read English but freeze when they need to speak.
Generic phrasebooks rarely include Cantonese, so learners cannot map a
sentence they already know how to say onto the English version. This project
pairs each English sentence with its Cantonese and Mandarin equivalents and a
short usage note, and provides simple tools to practise a few sentences a day.

## Features

- 88 everyday phrases across 11 categories (coffee shop, transport, hotel,
  airport, shopping, directions, dining, emergencies, bank, Christmas,
  New Year)
- Browse by category or search in English, Cantonese, or Mandarin
- A deterministic "daily set" — the same five phrases all day, a new set
  tomorrow — designed for a 15-minute daily routine
- A recall quiz: see the Chinese, say the English out loud, then check
- Export to Anki (tab-separated) for spaced-repetition review
- Optional pronunciation audio: generate an MP3 per phrase with edge-tts
- No required dependencies: Python 3.10+ standard library only
  (audio generation uses the optional `edge-tts` package)

## Quick start

```bash
git clone https://github.com/lxygary9527-sudo/cantonese-english-phrasebook.git
cd cantonese-english-phrasebook

python3 phrasebook.py categories
python3 phrasebook.py list --category coffee-shop
python3 phrasebook.py search boarding
python3 phrasebook.py daily --count 5
python3 phrasebook.py quiz --count 5
python3 phrasebook.py export-anki --output cards.tsv

# Optional: pronunciation MP3s (pip install edge-tts first)
python3 phrasebook.py audio --category bank --output-dir audio
```

Example output:

```text
[airport] I'd like an aisle seat, please.
  粤语: 唔该，我想要走廊位。
  普通话: 请给我过道座位。
  提示: aisle seat 过道座；window seat 靠窗座。
```

## Data format

Phrases live in [`data/phrases.json`](data/phrases.json). Each entry has an
`id`, `category`, `english`, `cantonese`, `mandarin`, and a short `note`
explaining when or how to use the sentence. Contributions of new phrases —
especially corrections to the Cantonese — are welcome; see
[CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

- [x] Audio pronunciation for every phrase (text-to-speech generation script)
- [ ] More categories: workplace, healthcare, phone calls
- [ ] Jyutping romanisation for the Cantonese column
- [ ] A simple web version for phone practice
- [ ] Mistake book: phrases you miss in the quiz come back the next day

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
