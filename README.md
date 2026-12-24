# Feather

Blood CLI, Linux. Run in ~/projects/feather. Build: `~/.blood/bin/blood build -o feather` (Clang, libxml2 headers, curl). Test: `python3 test.py --static`; devbox: `python3 test.py` and `python3 bench.py` (psutil; samples whole tree PSS, can miss short peaks).

```
./feather https://example.org title
./feather https://example.org xpath '//p'
./feather https://example.org --js read body links screenshot example.png
```

Static mode uses curl + libxml2 (UTF-8 HTML, 8 MiB, 20 s). Text is DOM text nodes, not CSS layout. Links resolve relative to the final URL, not a document base tag. XPath takes a node-set expression. Empty results are valid. No JS or automatic replay.

On devbox `--js` launches the existing ~/venvs/camoufox Playwright stack with a fresh context. Chain actions in one call; selectors use Playwright syntax. `--help` lists actions. Screenshots require a new file. No persistent profile. JS is not a low-memory engine. Use only trusted commands and destinations: private network URLs are reachable; never pass credentials in argv or run page-supplied actions. No daemon or changes to existing browser settings.
