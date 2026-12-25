# URL to markdown benchmark: do the facts survive?

A small, open benchmark that compares URL to markdown readers. It reads 24 public pages (docs, tables, JavaScript pages, PDFs, GitHub, npm, Stack Overflow, a feed, a 404) and checks one thing: **are the known facts of the page in the answer?**

**Result on 25 December 2026:** Citrel Reader 23 of 24, Jina Reader 18 (no key), MarkItDown 17 (local), trafilatura 12 (local).

> We make [Citrel Reader](https://reader.citrel.ai), and we chose the pages. Many of them are page kinds that we worked on. So run it yourself, and change `pages.json` to the pages that you need.

## Results

| Page | Kind | Citrel Reader | Jina Reader | MarkItDown | trafilatura |
|---|---|---|---|---|---|
| [docs-python](https://docs.python.org/3/library/asyncio.html) | Docs | yes | yes | yes | yes |
| [docs-mdn](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/418) | Docs | yes | yes | yes | yes |
| [docs-code](https://fastapi.tiangolo.com/tutorial/first-steps/) | Docs with code | yes | yes | yes | yes |
| [docs-go](https://go.dev/doc/tutorial/getting-started) | Docs with code | yes | yes | yes | yes |
| [wiki-article](https://en.wikipedia.org/wiki/Markdown) | Article | yes | yes | no: 403 | yes |
| [wiki-table](https://en.wikipedia.org/wiki/List_of_tallest_buildings) | Large table | yes | no: table lost | no: 403 | yes |
| [html-table](https://www.w3schools.com/html/html_tables.asp) | Table | yes | yes | no: 403 | no: refused |
| [essay](https://paulgraham.com/greatwork.html) | Article, old HTML | yes | yes | yes | yes |
| [rfc-html](https://www.rfc-editor.org/rfc/rfc9110.html) | Long page | yes | yes | yes | no: text missing |
| [rfc-text](https://www.rfc-editor.org/rfc/rfc2119.txt) | Plain text | yes | yes | yes | no: no text |
| [js-quotes](https://quotes.toscrape.com/js/) | JavaScript page | yes | no: text missing | no: text missing | no: text missing |
| [js-delayed](https://quotes.toscrape.com/js-delayed/) | JavaScript, text after 10 s | no: empty page | no: text missing | no: text missing | no: text missing |
| [js-spa](https://angular.dev/overview) | JavaScript page | yes | yes | yes | no: text missing |
| [github-readme](https://github.com/expressjs/express) | GitHub README | yes | yes | yes | yes |
| [github-issue](https://github.com/expressjs/express/issues/2237) | GitHub issue | yes | no: text missing | yes | yes |
| [npm](https://www.npmjs.com/package/express) | Package page | yes | no: 403 | no: 403 | no: refused |
| [stackoverflow](https://stackoverflow.com/questions/11227809/why-is-processing-a-sorted-array-faster-than-processing-an-unsorted-array) | Question and answer | yes | no: 403 | no: 403 | no: refused |
| [paper-pdf](https://bitcoin.org/bitcoin.pdf) | PDF, paper | yes | yes | yes | no: no text |
| [gov-pdf](https://www.irs.gov/pub/irs-pdf/fw9.pdf) | PDF, form | yes | yes | yes | no: no text |
| [nist-pdf](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) | PDF, long | yes | yes | yes | no: no text |
| [pricing](https://www.digitalocean.com/pricing/droplets) | Pricing page | yes | yes | yes | yes |
| [gov-page](https://www.gov.uk/vat-rates) | Government page | yes | yes | yes | yes |
| [feed](https://hnrss.org/frontpage) | RSS feed | yes | yes | yes | no: no text |
| [missing](https://httpbin.org/status/404) | Missing page (404) | yes | yes | yes | yes |
| **Total** | | **23 of 24** | **18 of 24** | **17 of 24** | **12 of 24** |

Each reader ran once, with its default options, from one home connection. Raw rows: [`results/2026-12-25.json`](results/2026-12-25.json).

## How to read the numbers

- **A pass** means that every fact in `pages.json` is in the markdown. For a table page, the answer must also have a markdown table. For the 404 page, the reader must report an error.
- **It does not score** clean output, link quality or speed. Both services can answer from a cache, so do not compare the times in the raw file.
- **js-delayed** adds its text after 10 seconds. No reader waited that long with its default options. Citrel Reader reads it with `render=always&wait_ms=10000`.
- **npm and Stack Overflow** refused the page requests of the other readers. Citrel Reader reads them through their public APIs.
- **trafilatura** extracts articles from HTML. It is not made for PDFs, feeds or plain text files. MarkItDown and trafilatura do not run JavaScript.
- **MarkItDown** got a 403 from Wikipedia and W3Schools with its default user agent. With your own user agent it may do better.
- **Jina Reader** ran without a key. With a key, or on another day, results can differ. In a trial run before this one, arXiv was blocked for users without a key, so we replaced that PDF. In the same step we corrected two facts of ours: one was wrong and one was too easy.

## Run it

Python 3.9 or later. The two services need no packages.

```bash
git clone https://github.com/guptaprakhariitr/url-to-markdown-facts-benchmark
cd url-to-markdown-facts-benchmark
export CITREL_KEY=...   # free trial key in one call: curl -s -X POST https://reader.citrel.ai/v1/agent/signup
python3 bench.py --readers citrel,jina --pages docs-python,wiki-table,js-quotes,gov-pdf
pip install trafilatura "markitdown[pdf]"   # for the two local readers
python3 bench.py --out results/my-run.json
```

A full run uses about 27 Citrel Reader units, more than one trial key has (20). Use `--pages` for a part, or a paid key ($1 per 1,000 units).

## Add a reader

Write a function in `bench.py` that takes a URL and returns `(markdown, None)` or `(None, "reason")`. Then add it to `READERS`. Pull requests with a new reader, or with a page that makes us fail, are welcome.

## License

MIT. The pages belong to their owners. This repository holds only addresses, short facts and scores.
