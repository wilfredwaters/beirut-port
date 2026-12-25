"""Voice the narration script (data/narration.csv) into audio/en/<id>.mp3 and audio/ar/<id>.mp3, with macOS
voices: Ava (Premium) for English, Majed for Arabic (Modern Standard Arabic, the only Arabic voice on macOS).
Writes each clip's length to data/narration_dur.csv for tools/build.py. Needs macOS `say` and `lame`.
Copied from baric-explosions/tools/narrate.py (Barič, 2026-12-25).

Spoken text only: SAY_FIX respells names the voices get wrong; the script itself stays as written.

    python3 tools/narrate.py            # every clip
    python3 tools/narrate.py blast dead # only these steps
    python3 tools/narrate.py --en       # English only
"""
import csv, os, re, subprocess, sys, tempfile, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = {'en': 'Ava (Premium)', 'ar': 'Majed'}
RATE = {'en': 175, 'ar': 190}   # words a minute: a little slower than the voices' default, for a map to be watched
SAY_FIX = {
    'en': [('Rhosus', 'Roe-suss'), ('Bosporus', 'Bosperus'), ('Piraeus', 'Pie-ree-us'), ('Barič', 'Bahritch'), ('Bitar', 'Bee-tar'),
           ('Sawan', 'Sa-wan'), ('Tayouneh', 'Tayoona'), ('Batumi', 'Ba-too-mee')],
    'ar': [],
}


ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = {2: 'twenty', 3: 'thirty', 4: 'forty', 5: 'fifty', 6: 'sixty', 7: 'seventy', 8: 'eighty', 9: 'ninety'}
DECADES = {'twenty': 'twenties', 'thirty': 'thirties', 'forty': 'forties', 'fifty': 'fifties', 'sixty': 'sixties', 'seventy': 'seventies', 'eighty': 'eighties', 'ninety': 'nineties'}


def two(n):
    return ONES[n] if n < 20 else TENS[n // 10] + ('-' + ONES[n % 10] if n % 10 else '')


def year_words(m):
    # English years as people say them: 1978 'nineteen seventy-eight', 2006 'two thousand six', 2026 'twenty twenty-six',
    # 1980s 'nineteen eighties' (the voice read years as plain numbers: 'one thousand nine hundred...', Wil).
    y, dec = int(m.group(1)), m.group(2)
    hi, lo = divmod(y, 100)
    if dec:
        return two(hi) + ' ' + DECADES.get(two(lo), two(lo) + 's')
    if hi == 20 and lo < 10:
        return 'two thousand' + (' ' + ONES[lo] if lo else '')
    return two(hi) + ' ' + ('hundred' if lo == 0 else ('oh ' + ONES[lo] if lo < 10 else two(lo)))


def spoken(lang, text):
    for a, b in SAY_FIX[lang]:
        text = text.replace(a, b)
    if lang == 'en':
        text = re.sub(r'(?<![\d,.])\b(1[89]\d\d|20\d\d)(s)?\b(?![,.]?\d)', year_words, text)
    return text


def main(only):
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'narration.csv'), newline='', encoding='utf-8')))
    durf = os.path.join(ROOT, 'data', 'narration_dur.csv')
    dur = {}
    if os.path.exists(durf):
        for r in csv.DictReader(open(durf, newline='')):
            dur[(r['id'], r['lang'])] = r['s']
    with tempfile.TemporaryDirectory() as tmp:
        for r in rows:
            if only and r['id'] not in only:
                continue
            for lang in LANGS:
                os.makedirs(os.path.join(ROOT, 'audio', lang), exist_ok=True)
                wav, mp3 = os.path.join(tmp, 'x.wav'), os.path.join(ROOT, 'audio', lang, r['id'] + '.mp3')
                subprocess.run(['say', '-v', VOICE[lang], '-r', str(RATE[lang]), '--data-format=LEI16@24000', '-o', wav, spoken(lang, r[lang])], check=True)
                with wave.open(wav) as w:
                    dur[(r['id'], lang)] = '%.2f' % (w.getnframes() / w.getframerate())
                subprocess.run(['lame', '--quiet', '-m', 'm', '-b', '48', wav, mp3], check=True)
                print(r['id'], lang, dur[(r['id'], lang)])
    with open(durf, 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['id', 'lang', 's'])
        for (i, lang), s in sorted(dur.items()):
            wr.writerow([i, lang, s])


if __name__ == '__main__':
    args = sys.argv[1:]
    LANGS = [a[2:] for a in args if a in ('--en', '--ar')] or ['en', 'ar']   # --en / --ar: one language only
    main(set(a for a in args if not a.startswith('--')))
