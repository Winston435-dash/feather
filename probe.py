"""Real-world query checks for Feather. Run on devbox (needs the --js browser): python3 probe.py"""
import json, re, subprocess, sys, time

CASES = [
    ('hn_titles', 'https://news.ycombinator.com',
     ['xpath', '//tr[contains(@class,"athing")]//span[@class="titleline"]/a/text()'],
     lambda s: len(s.strip().splitlines()) >= 20),
    ('hn_scores_axis', 'https://news.ycombinator.com',
     ['xpath', '//tr[contains(@class,"athing")]/following-sibling::tr[1]//span[@class="score"]'],
     lambda s: len(s.strip().splitlines()) >= 10 and all(re.match(r'^\d+ points$', l) for l in s.strip().splitlines())),
    ('hn_links', 'https://news.ycombinator.com',
     ['links'],
     lambda s: len(s.strip().splitlines()) >= 50 and all(l.startswith(('http://', 'https://', 'mailto:')) for l in s.strip().splitlines())),
    ('wiki_headings', 'https://en.wikipedia.org/wiki/Web_scraping',
     ['xpath', '//h2[@id]/text()'],
     lambda s: 'Techniques' in s),
    ('wiki_list_items', 'https://en.wikipedia.org/wiki/Web_scraping',
     ['xpath', '//div[@id="mw-content-text"]//ul/li'],
     lambda s: len(s.strip().splitlines()) >= 10),
    ('wiki_paragraph_links', 'https://en.wikipedia.org/wiki/Web_scraping',
     ['xpath', '//div[@id="mw-content-text"]//p//a/@href'],
     lambda s: len(s.strip().splitlines()) >= 20 and all(l.startswith(('https://en.wikipedia.org/', '#')) for l in s.strip().splitlines())),
    ('wiki_references', 'https://en.wikipedia.org/wiki/Web_scraping',
     ['xpath', '//sup[contains(@class,"reference")]/a'],
     lambda s: len(s.strip().splitlines()) >= 5 and all(l.startswith('[') for l in s.strip().splitlines())),
    ('bing_search', 'https://www.bing.com/search?q=blood+programming+language',
     ['xpath', '//li[contains(@class,"b_algo")]//h2//a'],
     lambda s: len(s.strip().splitlines()) >= 3),
    ('quote_tags_static', 'https://quotes.toscrape.com/',
     ['xpath', '//div[@class="tags"]//a[@class="tag"]/text()'],
     lambda s: 'change' in s),
    ('books_links', 'https://books.toscrape.com/',
     ['xpath', '//article[@class="product_pod"]//h3/a/@title'],
     lambda s: len(s.strip().splitlines()) == 20),
    ('quotes_js_next', 'https://quotes.toscrape.com/js/',
     ['--js', 'click', 'a:has-text("Next")', 'wait', '.quote', 'read', '.quote'],
     lambda s: '“' in s),
    ('wiki_js_search', 'https://www.wikipedia.org',
     ['--js', 'fill', 'input[name=search]', 'blood programming language', 'press', 'Enter',
      'wait', '.mw-search-result-heading', 'read', '.mw-search-result-heading'],
     lambda s: 'programming language' in s),
]

out = []
for name, url, args, check in CASES:
    t = time.monotonic()
    p = subprocess.run(['./feather', url, *args], capture_output=True, text=True, timeout=60)
    dt = round(time.monotonic() - t, 2)
    ok = p.returncode == 0 and check(p.stdout)
    first = p.stdout.strip().splitlines()[:2]
    out.append(dict(name=name, ok=ok, rc=p.returncode, s=dt, lines=len(p.stdout.splitlines()), first=first, err=p.stderr.strip()[:120]))
    print(('PASS ' if ok else 'FAIL ') + name, dt, 's', len(p.stdout.splitlines()), 'lines', first[:1], p.stderr.strip()[:100])

BAD = [
    ('404', 'https://en.wikipedia.org/wiki/This_page_does_not_exist_xyz123', ['title'], lambda p: p.returncode != 0),
    ('count_nodeset', 'https://example.org', ['xpath', 'count(//p)'], lambda p: p.returncode != 0),
    ('bad_xpath', 'https://example.org', ['xpath', '//p['], lambda p: p.returncode != 0),
    ('file_url', 'file:///etc/hosts', ['text'], lambda p: p.returncode != 0),
    ('bad_mode', 'https://example.org', ['markdown'], lambda p: p.returncode != 0),
    ('empty_result', 'https://example.org', ['xpath', '//nosuchelement'], lambda p: p.returncode == 0 and p.stdout == ''),
    ('xpath_quote', 'https://example.org', ['xpath', "//p[contains(., 'documentation')]"], lambda p: p.returncode == 0 and 'documentation' in p.stdout),
    ('js_eval', 'https://example.org', ['--js', 'eval', 'document.title'], lambda p: p.returncode == 0 and p.stdout.strip() == 'Example Domain'),
]
for name, url, args, check in BAD:
    p = subprocess.run(['./feather', url, *args], capture_output=True, text=True, timeout=60)
    ok = check(p)
    print(('PASS ' if ok else 'FAIL ') + name, 'rc=' + str(p.returncode), repr(p.stdout.strip()[:80]), p.stderr.strip()[:80])
    out.append(dict(name=name, ok=ok, rc=p.returncode, stdout=p.stdout.strip()[:200], err=p.stderr.strip()[:150]))
print('\nSUMMARY', sum(x['ok'] for x in out), '/', len(out))
json.dump(out, open('probe-results.json', 'w'), indent=2)
sys.exit(0 if all(x['ok'] for x in out) else 1)
