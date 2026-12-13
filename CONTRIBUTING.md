# Contributing

Thanks for helping Cantonese speakers practise spoken English.

## Adding or fixing a phrase

1. Edit `data/phrases.json`. Each phrase needs:
   - `id`: `<category>-<number>`, unique across the file
   - `category`: an existing category, or propose a new one in your pull request
   - `english`: a natural sentence a native speaker would actually say
   - `cantonese`: written Cantonese (口语化粤语), not formal written Chinese
   - `mandarin`: the Mandarin equivalent
   - `note`: a short usage tip — when to say it, or a useful word pattern
2. Run the tests: `python3 -m unittest discover -s tests -v`
3. Open a pull request explaining where the phrase is used in real life.

## Corrections

Cantonese wording varies by region (Hong Kong, Macau, Guangdong). If a phrase
sounds unnatural where you live, open an issue with your version and where it
is used — regional variants are welcome.

## Code changes

Keep the tool dependency-free (Python standard library only) so anyone can run
it with a plain `python3`. Add a test for new behaviour.
