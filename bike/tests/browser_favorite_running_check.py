r"""Check favorites during a demo workout on an isolated server only.

Run with: .venv\Scripts\python tests/browser_favorite_running_check.py --serve
"""
import argparse
import os

from playwright.sync_api import expect, sync_playwright
from browser_cockpit_check import isolated_server, safe_url


def run(base):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='msedge', headless=True)
        page = browser.new_page(viewport={'width': 800, 'height': 480})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        try:
            state = page.request.get(base + '/api/state').json()
            assert state['mode'] == 'demo' and not state['running']
            page.goto(base + '/#/training')
            page.get_by_role('button', name='Training starten', exact=True).click()
            expect(page.get_by_role('button', name='Training beenden', exact=True)).to_be_visible()
            before = page.request.get(base + '/api/state').json()
            assert before['running'] and before['mode'] == 'demo'
            page.get_by_role('button', name='Training auswählen', exact=True).click()
            card = page.locator('.catalog-card').first
            button = card.locator('.favorite-button')
            expect(button).to_be_enabled()
            button.click()
            expect(button).to_have_attribute('aria-pressed', 'true')
            assert page.request.get(base + '/api/state').json()['session_id'] == before['session_id']
            expect(card.get_by_role('button', name='Training vorbereiten', exact=True)).to_be_disabled()
            page.get_by_role('button', name='Training', exact=True).click()
            page.get_by_role('button', name='Training beenden', exact=True).click()
            assert not page.request.get(base + '/api/state').json()['running']
            assert not errors, errors
            print('Favorite during demo workout OK: active session preserved, selection locked.')
        finally:
            browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve', action='store_true')
    args = parser.parse_args()
    base, parsed = safe_url(os.environ.get('BIKE_TEST_URL', 'http://127.0.0.1:8048'))
    with isolated_server(base, parsed, args.serve):
        run(base)
