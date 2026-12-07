"""Keep the promotion in the static HTML so it also works without JavaScript."""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLE = '<link rel="stylesheet" href="/assets/guide-promotion.css">'
BLOCK = """<section class="guide-promotion" aria-labelledby="guide-promotion-title">
  <h2 id="guide-promotion-title">Keep creating with Digital Tilda</h2>
  <div class="offers">
    <p><a href="https://aimembership.io/c/digital-twin-community/about">Join my Digital Twin Community</a>Learn how to build a digital twin for your content and ask questions as you go.</p>
    <p><a href="https://talkingcut.com/">Try TalkingCut</a>Use my AI video editor to cut your footage and add captions.</p>
  </div>
</section>"""


def updated(html):
    if STYLE not in html:
        html = html.replace('</head>', STYLE + '\n</head>', 1)
    existing = re.search(r'<section class="guide-promotion"[^>]*>.*?</section>', html, re.S)
    if existing:
        return html[:existing.start()] + BLOCK + html[existing.end():]
    main = re.search(r'<main\b[^>]*>', html)
    if not main or '</main>' not in html:
        raise ValueError('Guide has no main landmark')
    if 'class="guide-library"' in html:
        at = main.end()
    else:
        end = re.search(r'<(?:footer|div) class="page-end"|<div class="guide-end"|<a class="text-link return"', html[main.end():html.index('</main>')])
        at = main.end() + end.start() if end else html.index('</main>')
    return html[:at] + '\n' + BLOCK + '\n' + html[at:]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='update guide HTML in place')
    write = parser.parse_args().write
    checked, missing = 0, []
    for page in sorted((ROOT / 'guides').rglob('*.html')):
        html = page.read_text(encoding='utf-8')
        if re.search(r'<meta\b[^>]*http-equiv=["\']refresh["\']', html, re.I):
            continue
        checked += 1
        new = updated(html)
        if new != html:
            missing.append(page.relative_to(ROOT))
            if write:
                page.write_text(new, encoding='utf-8')
    print(f'{checked} guide pages checked. {len(missing)} ' + ('updated.' if write else 'need an update.'))
    if missing and not write:
        print(*missing, sep='\n')
        raise SystemExit(1)
