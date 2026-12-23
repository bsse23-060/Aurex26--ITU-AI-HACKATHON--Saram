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
