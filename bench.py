#!/usr/bin/env python3
"""Do the facts of a page survive the trip from URL to markdown?

Reads each page in pages.json with each reader, and checks that known facts are in the answer.
Usage: python3 bench.py [--readers citrel,jina,trafilatura,markitdown] [--out results/run.json]
Keys (optional): CITREL_KEY, JINA_KEY. Local readers need: pip install trafilatura "markitdown[pdf]"
"""
import argparse, concurrent.futures as cf, datetime, json, os, re, time, urllib.error, urllib.parse, urllib.request

UA = os.environ.get('BENCH_UA', 'url-to-markdown-benchmark/1.0')

def get(url, headers=None, data=None, timeout=70):
    req = urllib.request.Request(url, data=data, headers={'User-Agent': UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e: return e.code, e.read().decode('utf-8', 'replace')

def citrel(url):
    key = os.environ.get('CITREL_KEY')
    if not key: raise SystemExit('Set CITREL_KEY (free trial, one call): curl -s -X POST https://reader.citrel.ai/v1/agent/signup')
    s, t = get('https://reader.citrel.ai/r?format=json&url=' + urllib.parse.quote(url, safe=''), {'Authorization': f'Bearer {key}'})
    j = json.loads(t)
    if not j.get('ok'):
        return None, str((j.get('error') or {}).get('code') or (j.get('blocked') or {}).get('reason') or s)
    return j.get('markdown') or '', None

def jina(url):
    key = os.environ.get('JINA_KEY')
    s, t = get('https://r.jina.ai/' + url, {'Authorization': f'Bearer {key}'} if key else {})
    if s >= 400: return None, f'http_{s}'
    m = re.search(r'^Warning: Target URL returned error (\d+)', t, re.M) # Jina's own words for a failed page
    if m: return None, f'http_{m[1]}'
    return t.split('Markdown Content:', 1)[-1], None

def trafilatura(url):
    import trafilatura as tr
    d = tr.fetch_url(url)
    if not d: return None, 'no_answer'
    x = tr.extract(d, output_format='markdown', include_tables=True, include_links=True)
    return (x, None) if x else (None, 'no_text')

def markitdown(url):
    from markitdown import MarkItDown
    try: return MarkItDown().convert(url).text_content, None
    except Exception as e: return None, f'{type(e).__name__}: {str(e)[:60]}'

READERS = {'citrel': (citrel, 0), 'jina': (jina, 3.2), 'trafilatura': (trafilatura, 0), 'markitdown': (markitdown, 0)} # pause: stay under Jina's 20 a minute without a key

norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'[\\*_`]', '', s)).lower()

def judge(page, text, error):
    if page.get('expect_error'): return error is not None, 'error reported' if error else 'returned as content'
    if error: return False, error
    t = norm(text)
    missing = [f for f in page['facts'] if norm(f) not in t]
    if missing: return False, 'missing: ' + ', '.join(missing)
    if page.get('table') and not re.search(r'^\s*\|?[\s:|-]*---[\s:|-]*$', text, re.M): return False, 'facts there, table shape lost'
    return True, ''

def run(name, pages):
    fn, pause = READERS[name]; out = []
    for p in pages:
        t0 = time.time()
        try: text, error = fn(p['url'])
        except SystemExit: raise
        except Exception as e: text, error = None, type(e).__name__
        dt = time.time() - t0
        ok, why = judge(p, text or '', error)
        out.append({'reader': name, 'page': p['id'], 'pass': ok, 'why': why, 'seconds': round(dt, 2), 'chars': len(text or '')})
        time.sleep(max(0, pause - dt))
    return out

def main():
    a = argparse.ArgumentParser(); a.add_argument('--readers', default='citrel,jina,trafilatura,markitdown'); a.add_argument('--pages', help='only these page ids, comma separated'); a.add_argument('--out'); a = a.parse_args()
    pages = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pages.json')))
    if a.pages: pages = [p for p in pages if p['id'] in a.pages.split(',')]
    names = a.readers.split(',')
    with cf.ThreadPoolExecutor(len(names)) as ex: rows = [r for x in ex.map(lambda n: run(n, pages), names) for r in x]
    by = {(r['reader'], r['page']): r for r in rows}
    print('| Page | ' + ' | '.join(names) + ' |\n|---|' + '---|' * len(names))
    for p in pages: print(f"| {p['id']} | " + ' | '.join('yes' if by[n, p['id']]['pass'] else f"no ({by[n, p['id']]['why']})" for n in names) + ' |')
    for n in names:
        r = [x for x in rows if x['reader'] == n]; s = sorted(x['seconds'] for x in r)
        print(f"{n}: {sum(x['pass'] for x in r)}/{len(r)} pages, median {s[len(s)//2]} s")
    if a.out: json.dump({'date': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), 'rows': rows}, open(a.out, 'w'), indent=1)

if __name__ == '__main__': main()
