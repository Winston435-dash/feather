# Feather

Blood CLI, Linux. Run in ~/projects/feather. Build: `~/.blood/bin/blood build -o feather` (Clang, libxml2 headers, curl). Test: `python3 probe2.py` and `python3 test.py --static`; devbox: `python3 test.py` and `python3 probe.py` (live sites). Bench: `python3 bench.py` (needs psutil; samples whole-tree PSS every 5 ms and can miss short peaks).

```
./feather https://example.org title
./feather https://example.org xpath '//p'
./feather https://example.org --js read body links screenshot example.png
```

Static mode uses curl + raw bytes + libxml2: charset from the HTTP Content-Type, else `<meta charset>`/BOM, else UTF-8. 8 MiB, 20 s. Text is DOM text nodes, not CSS layout. Links resolve relative to the final URL, not a document base tag; fragment-only hrefs come out as `#id`. XPath takes a node-set expression (empty result is valid; `count()` is refused). No JS, meta-refresh, or automatic replay.

On devbox `--js` launches the existing ~/venvs/camoufox Playwright stack with a fresh context. Chain actions in one call; selectors use Playwright syntax and take the first match. `--help` lists actions. Screenshots require a new file. No persistent profile. JS is not a low-memory engine. Use only trusted commands and destinations: private network URLs are reachable; never pass credentials in argv or run page-supplied actions. No daemon or changes to existing browser settings.
