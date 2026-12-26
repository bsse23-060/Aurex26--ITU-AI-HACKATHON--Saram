"""Optional end-to-end smoke: pip install playwright; playwright install chromium.
Run this script from any directory. Uses a temporary loopback server only.
Set PLAYWRIGHT_CHANNEL=chrome to use an installed Chrome browser.
"""
from pathlib import Path
import functools
import http.server
import os
import threading
from playwright.sync_api import sync_playwright, expect

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def run():
    docs = Path(__file__).resolve().parents[1] / 'docs'
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(docs)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            launch = {'headless': True}
            if os.getenv('PLAYWRIGHT_CHANNEL'):
                launch['channel'] = os.environ['PLAYWRIGHT_CHANNEL']
            browser = p.chromium.launch(**launch)
            page = browser.new_page(viewport={'width': 390, 'height': 844})
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            expect(page.get_by_role('progressbar', name='Estimated mastery')).to_be_visible()
            page.get_by_text('Compare a full learning session',exact=True).click()
            page.locator('#answers').fill('C I C C')
            page.locator('#replay').click()
            expect(page.locator('#performance')).to_have_text('3 correct of 4 observations (75% correct).')
            previous=page.locator('#mastery').inner_text()
            page.locator('#answers').fill('C X')
            page.locator('#replay').click()
            expect(page.locator('#sequenceError')).to_contain_text('Enter 1–100')
            expect(page.locator('#mastery')).to_have_text(previous)
            page.locator('#correct').click()
            expect(page.locator('#performance')).to_have_text('4 correct of 5 observations (80% correct).')
            page.locator('#reset').click()
            expect(page.locator('#performance')).to_have_text('No observations yet.')
            for _ in range(20):
                page.get_by_role('button',name='Easy',exact=True).click()
            expect(page.locator('#interval')).to_have_text('3650.00 days')
            page.get_by_role('button',name='Forgot').click()
            expect(page.locator('#interval')).to_have_text('0.50 days')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()

if __name__ == '__main__':
    run()
    print('Mobile browser smoke passed')
