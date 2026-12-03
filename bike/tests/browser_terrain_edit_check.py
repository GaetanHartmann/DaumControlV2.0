r"""Verify a terrain profile keeps virtual grades when copied and edited.

Run with: .venv\Scripts\python tests/browser_terrain_edit_check.py --serve
All operations use a temporary demo database, without hardware access.
"""
import argparse
import os

from playwright.sync_api import expect, sync_playwright
from browser_cockpit_check import isolated_server, safe_url


def run(base):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='msedge', headless=True)
        page = browser.new_page(viewport={'width': 1000, 'height': 800})
        try:
            assert page.request.get(base + '/api/state').json()['mode'] == 'demo'
            page.goto(base + '/#/trainings')
            page.get_by_label('Profil suchen', exact=True).fill('Gipfel und Abfahrt')
            card = page.locator('.catalog-card').filter(has_text='Berg & Tal 45 · Gipfel und Abfahrt')
            expect(card).to_be_visible()
            card.get_by_role('button', name='Als Kopie bearbeiten', exact=True).click()
            editor = page.get_by_role('dialog', name='Trainingsprofil bearbeiten')
            editor.get_by_label('Watt Abschnitt 1', exact=True).fill('55')
            editor.get_by_role('button', name='Trainingsprofil speichern', exact=True).click()
            expect(editor).to_have_count(0)
            plans = page.request.get(base + '/api/catalog').json()['plans']
            original = next(p for p in plans if p['name'] == 'Berg & Tal 45 · Gipfel und Abfahrt')
            copy = next(p for p in plans if p['name'] == original['name'] + ' · eigene Kopie')
            assert copy['steps'][0]['watts'] == 55
            assert [s['grade_percent'] for s in copy['steps']] == [s['grade_percent'] for s in original['steps']]
            assert not page.request.get(base + '/api/state').json()['running']
            print('Terrain copy/edit OK: virtual grades retained, no workout started.')
        finally:
            browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve', action='store_true')
    args = parser.parse_args()
    base, parsed = safe_url(os.environ.get('BIKE_TEST_URL', 'http://127.0.0.1:8049'))
    with isolated_server(base, parsed, args.serve):
        run(base)
