#!/usr/bin/env python3
"""Check <title> and meta description lengths on every page of the site.

Usage (from anywhere):  python3 scripts/check-titles.py
Reads every index.html and 404.html under the repo root (skipping .git,
node_modules, .wrangler, functions and scripts), prints each page's path,
title length and meta description length (decoded text, so &amp; counts
as 1 character), and exits 1 if any title is over 60 characters or any
meta description is over 155. A page with no <title> also fails; a page
with no meta description (404.html) prints '-' and does not fail. Plain Python 3, no extra packages.
"""
import html
import os
import re
import sys

TITLE_MAX = 60
DESC_MAX = 155
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'.git', 'node_modules', '.wrangler', 'functions', 'scripts'}


def pages():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name == 'index.html' or (name == '404.html' and dirpath == ROOT):
                yield os.path.join(dirpath, name)


def text(pattern, source):
    m = re.search(pattern, source, flags=re.I | re.S)
    if not m:
        return None
    return re.sub(r'\s+', ' ', html.unescape(m.group(1))).strip()


def url_path(path):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    return '/' + rel[:-len('index.html')] if rel.endswith('index.html') else '/' + rel


def main():
    failures = []
    rows = []
    for path in pages():
        with open(path, encoding='utf-8') as f:
            src = f.read()
        title = text(r'<title[^>]*>(.*?)</title>', src)
        desc = text(r'<meta\s+name="description"\s+content="([^"]*)"', src)
        page = url_path(path)
        t_len = len(title) if title is not None else None
        d_len = len(desc) if desc is not None else None
        rows.append((page, t_len, d_len))
        if title is None:
            failures.append(f'{page}: no <title>')
        elif t_len > TITLE_MAX:
            failures.append(f'{page}: title is {t_len} characters (max {TITLE_MAX}): {title}')
        if desc is not None and d_len > DESC_MAX:
            failures.append(f'{page}: meta description is {d_len} characters (max {DESC_MAX})')

    width = max(len(r[0]) for r in rows)
    print(f'{"page".ljust(width)}  title  desc')
    for page, t_len, d_len in rows:
        print(f'{page.ljust(width)}  {str(t_len if t_len is not None else "-").rjust(5)}  {str(d_len if d_len is not None else "-").rjust(4)}')
    print()
    if failures:
        print('FAIL:')
        for line in failures:
            print('  ' + line)
        print(f'check-titles: {len(rows)} pages, {len(failures)} problem(s); limits title <= {TITLE_MAX}, description <= {DESC_MAX}')
        return 1
    print(f'check-titles: {len(rows)} pages, all titles <= {TITLE_MAX} and all meta descriptions <= {DESC_MAX}. PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
