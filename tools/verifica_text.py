#!/usr/bin/env python3
"""Poarta de verificare pentru textele Anei-Maria (site + postări).

Fiecare regulă vine dintr-o greșeală reală (vezi claude/lectii.md în proiect).
BLOCHEAZĂ = textul nu pleacă (commit refuzat / exit 1). AVERTIZEAZĂ = se afișează, dar nu blochează.

Folosire:
  python3 tools/verifica_text.py site                      # verifică toate paginile .html
  python3 tools/verifica_text.py post --platforma fb fisier.txt [--fara-linkuri] [--workshop]
  echo "text" | python3 tools/verifica_text.py post --platforma ig -
  python3 tools/verifica_text.py test                      # dovada: regulile prind greșelile vechi
"""
import argparse, html, pathlib, re, sys, unicodedata

def norm(s):
    s = unicodedata.normalize('NFC', s).replace('ş', 'ș').replace('ţ', 'ț').replace('Ş', 'Ș').replace('Ţ', 'Ț')
    return s

# (id, regex, mesaj, sursa lecției)
BLOCK = [
    ('L01-prima-sedinta', r'\bprima\s+(ș|s)edin(ț|t)(ă|a)\b(?=[^.!?\n]{0,40}(cunoa(ș|s)tere|gratuit|30\s+de\s+minute))',
     '„prima ședință” → „ședința de cunoaștere” (una singură per client)', '19 nov'),
    ('L01-prima-discutie', r'\bprima\s+discu(ț|t)ie\b',
     '„prima discuție” → „ședința de cunoaștere”', '19 nov'),
    ('L02-liceu', r'(am\s+predat|am\s+fost\s+profesoar\w*|fost(ă|a)\s+profesoar\w*|ani\s+(la\s+catedr(ă|a)|de\s+predare))[^.!?\n]{0,60}\bliceu',
     'Ana a predat la școala generală, nu la liceu', '23 nov'),
    ('L08-chemistry', r'\bchemistry\b',
     '„sesiune de chemistry” → „ședința de cunoaștere” (termen în română)', '3 dec'),
    ('L03-cuvinte', r'\br(ă|a)sp(â|a)nt\w*|\br(ă|a)scruc\w*',
     'Fără „răspântie” / „răscruce” (preferința Anei)', '19 nov'),
]
WARN = [
    ('L04-atelier', r'\batelier\w*', '„workshop”, nu „atelier” (verifică dacă nu e un nume propriu sau arhivă)'),
    ('L05-femei', r'\bfemei\w*', 'Publicul adult nu mai e doar „femei” (din 19 nov): verifică dacă e intenționat'),
]
POST_BLOCK = [
    ('L06-iasi', r'#ia(s|ș)i\b', 'Fără #Iasi pe postări generale (coachingul e online); doar la workshopuri concrete (--workshop)'),
]
LINK = r'(https?://|www\.|\b[a-z0-9-]+\.(ro|com|me|ly|link)\b(/\S*)?)'

SITE_SKIP = {'en'}  # varianta EN are revizuire separată
SITE_SKIP_FILES = {'googlef100e5cf52cf2ba6.html'}

def text_from_html(raw):
    # textele din atribute contează și ele: Google și Facebook afișează meta description / og:*, iar alt/title apar pe pagină
    attrs = ' '.join(m.group(2) for m in re.finditer(r'(?is)\b(content|alt|title|aria-label)\s*=\s*"([^"]*)"', raw))
    raw = raw + ' ' + attrs
    raw = re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>', ' ', raw)
    raw = re.sub(r'(?is)<!--.*?-->', ' ', raw)
    raw = re.sub(r'(?s)<[^>]+>', ' ', raw)
    return norm(html.unescape(raw))

def check(text, rules):
    hits = []
    for rid, rx, msg, *_ in rules:
        for m in re.finditer(rx, text, flags=re.I):
            a, b = max(0, m.start() - 40), min(len(text), m.end() + 40)
            ctx = re.sub(r'\s+', ' ', text[a:b]).strip()
            hits.append((rid, msg, ctx))
    return hits

def report(name, blocks, warns):
    for rid, msg, ctx in blocks:
        print(f'BLOCHEAZĂ [{rid}] {name}: {msg}\n    … {ctx} …')
    for rid, msg, ctx in warns:
        print(f'avertizare [{rid}] {name}: {msg}\n    … {ctx} …')

def run_site(root):
    nblock = 0
    for p in sorted(pathlib.Path(root).rglob('*.html')):
        rel = p.relative_to(root)
        if rel.parts[0] in SITE_SKIP or rel.name in SITE_SKIP_FILES or rel.parts[0].startswith('.'):
            continue
        t = text_from_html(p.read_text(encoding='utf-8', errors='ignore'))
        b = check(t, BLOCK)
        report(str(rel), b, [])
        nblock += len(b)
    print(f'\nSite: {nblock} probleme care blochează.' if nblock else '\nSite: OK, nicio problemă care blochează.')
    return 1 if nblock else 0

def run_post(text, platforma, fara_linkuri, workshop):
    text = norm(text)
    rules = BLOCK + ([] if workshop else POST_BLOCK)
    if platforma == 'fb' and fara_linkuri:
        rules = rules + [('L07-link-fb', LINK, 'Pagina FB și-a consumat linkurile pe luna asta: fără URL sau domeniu („pe site-ul meu”, „scrie-mi în privat”)')]
    b = check(text, rules); w = check(text, WARN)
    report(f'postare {platforma}', b, w)
    print('\nPostare: BLOCATĂ.' if b else '\nPostare: OK.')
    return 1 if b else 0

def run_test():
    """Dovada că fiecare regulă prinde greșeala reală care a creat-o, și nu prinde textul corect."""
    cazuri = [
        ('Prima ședință de cunoaștere e gratuită.', True),
        ('Prima discuție e gratuită.', True),
        ('Prima ședință e gratuită și durează 30 de minute.', True),
        ('Acordul părintelui, semnat înainte de prima ședință de coaching.', False),
        ('Am predat 11 ani la liceu.', True),
        ('Ca fostă profesoară de liceu, am văzut...', True),
        ('Ești la o răspântie?', True),
        ('programează o sesiune de chemistry', True),
        ('Ședința de cunoaștere e gratuită.', False),
        ('Am predat 11 ani limba română la școala generală.', False),
        ('„Și tu ce vrei să faci după liceu?”', False),
        ('Exerciții pentru liceu, clasele IX–XII.', False),
    ]
    ok = True
    for t, trebuie in cazuri:
        prins = bool(check(norm(t), BLOCK))
        stare = 'ok ' if prins == trebuie else 'EȘEC'
        ok &= prins == trebuie
        print(f'{stare} {"prinde " if trebuie else "lasă   "} {t}')
    fb = 'Găsești harta pe anamariabrad.ro/instrumente'
    prins = bool(check(fb, [('L07', LINK, '')]))
    print(f'{"ok " if prins else "EȘEC"} prinde  {fb} (FB fără linkuri)'); ok &= prins
    prins = bool(check('#coaching #Iasi', POST_BLOCK))
    print(f'{"ok " if prins else "EȘEC"} prinde  #Iasi pe postare generală'); ok &= prins
    meta = '<meta name="description" content="Prima ședință de cunoaștere e gratuită.">'
    prins = bool(check(text_from_html(meta), BLOCK))
    print(f'{"ok " if prins else "EȘEC"} prinde  greșeala ascunsă în meta description'); ok &= prins
    print('\nToate regulile funcționează.' if ok else '\nCEL PUȚIN O REGULĂ NU FUNCȚIONEAZĂ.')
    return 0 if ok else 1

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('site'); s.add_argument('root', nargs='?', default=str(pathlib.Path(__file__).resolve().parent.parent))
    p = sub.add_parser('post'); p.add_argument('fisier'); p.add_argument('--platforma', choices=['fb', 'ig', 'linkedin', 'tiktok', 'grup'], required=True)
    p.add_argument('--fara-linkuri', action='store_true'); p.add_argument('--workshop', action='store_true')
    sub.add_parser('test')
    a = ap.parse_args()
    if a.cmd == 'site': sys.exit(run_site(a.root))
    if a.cmd == 'test': sys.exit(run_test())
    txt = sys.stdin.read() if a.fisier == '-' else pathlib.Path(a.fisier).read_text(encoding='utf-8')
    sys.exit(run_post(txt, a.platforma, a.fara_linkuri, a.workshop))
