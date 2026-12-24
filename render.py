"""Optional Playwright adapter. No persistent user profile or open debug port."""
import json
import sys
from pathlib import Path
from camoufox.pkgman import launch_path
from playwright.sync_api import sync_playwright, Error


def render(page, url, args):
    page.set_default_timeout(12000)
    response = page.goto(url, timeout=25000)
    if response and not response.ok:
        raise ValueError(f'HTTP {response.status}')
    def loc(selector):
        return page.locator(selector).first

    actions = iter(args or ['text'])
    for op in actions:
        match op:
            case 'click': loc(next(actions)).click()
            case 'wait': loc(next(actions)).wait_for()
            case 'fill': loc(next(actions)).fill(next(actions))
            case 'press': page.keyboard.press(next(actions))
            case 'read': print(loc(next(actions)).inner_text())
            case 'text': print(page.locator('body').inner_text())
            case 'title': print(page.title())
            case 'html': print(page.content())
            case 'links':
                for href in page.locator('a[href]').evaluate_all('as => as.map(a => a.href)'):
                    print(href)
            case 'eval':
                value = page.evaluate(next(actions))
                print(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False))
            case 'screenshot':
                path = Path(next(actions))
                data = page.screenshot(full_page=True, type='png')
                with path.open('xb') as f:
                    f.write(data)
            case _: raise ValueError(f'unknown action: {op}')


if __name__ == '__main__':
    try:
        with sync_playwright() as pw:
            with pw.firefox.launch(executable_path=str(launch_path()), headless=True) as browser:
                render(browser.new_page(), sys.argv[1], sys.argv[2:])
    except StopIteration:
        sys.exit('missing action argument')
    except (Error, OSError, ValueError) as exc:
        sys.exit(str(exc))
