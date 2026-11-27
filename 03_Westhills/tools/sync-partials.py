"""Copy partials/header.html and partials/footer.html into every page.

Each page marks the spots with <!-- @header --> ... <!-- /@header --> and
<!-- @footer --> ... <!-- /@footer -->. Run after editing a partial:

    python tools/sync-partials.py

The pages stay plain HTML (no build step to view or deploy them).
"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ['index.html', 'about.html', 'services.html', 'service-finance.html', 'service-strategy.html', 'service-hr.html',
         'blogs.html'] + ['blog-%d.html' % i for i in range(1, 7)] + ['contact.html']


def read(path):
    with io.open(path, encoding='utf-8') as f:
        return f.read()


for name in ('header', 'footer'):
    globals()[name] = read(os.path.join(ROOT, 'partials', name + '.html')).rstrip('\n')

for page in PAGES:
    path = os.path.join(ROOT, page)
    if not os.path.exists(path):
        continue
    src = read(path)
    out = src
    for name in ('header', 'footer'):
        pattern = re.compile(r'(<!-- @%s -->).*?(<!-- /@%s -->)' % (name, name), re.S)
        if not pattern.search(out):
            raise SystemExit('%s: missing <!-- @%s --> markers' % (page, name))
        out = pattern.sub(lambda m: m.group(1) + '\n' + globals()[name] + '\n  ' + m.group(2), out)
    if out != src:
        with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(out)
        print('updated', page)
    else:
        print('unchanged', page)
