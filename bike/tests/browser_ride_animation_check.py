r"""Telemetry-driven ride animation on an isolated demo server with synthetic WebSocket.

Run with: .venv\Scripts\python tests/browser_ride_animation_check.py --serve
No physical devices or live workout are touched.
"""
import argparse
import json
import os

from playwright.sync_api import expect, sync_playwright
from browser_cockpit_check import isolated_server, safe_url


def run(base):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='msedge', headless=True)
        page = browser.new_page(viewport={'width': 800, 'height': 480})
        page.set_default_timeout(10000)
        errors, sockets = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        try:
            state = page.request.get(base + '/api/state').json()
            assert state['mode'] == 'demo' and not state['running']
            state.update(running=True, paused=False, session_state='running', session_id='animation-test')
            state['measurements']['cadence'].update(value=80, available=True, stale=False)
            state['measurements']['speed'].update(value=22, available=True, stale=False)
            def route(socket):
                sockets.append(socket)
                socket.send(json.dumps(state))
            page.route_web_socket('**/ws', route)
            page.add_init_script("localStorage.setItem('studio-view', 'ride')")
            page.goto(base + '/#/training')
            status = page.locator('.ride-motion-status')
            leg = page.locator('.rider-leg-front')
            wheel = page.locator('.landscape .wheel').first
            expect(status).to_contain_text('Treten · Bewegung gemeldet · Demo, simuliert')
            expect(leg).to_have_css('animation-play-state', 'running')
            expect(wheel).to_have_css('animation-play-state', 'running')
            before = leg.evaluate('(n)=>getComputedStyle(n).d')
            page.wait_for_timeout(250)
            assert before != leg.evaluate('(n)=>getComputedStyle(n).d'), 'Leg path must actually move.'

            state['measurements']['cadence']['value'] = 0
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Kein Treten gemeldet · Bewegung gemeldet')
            expect(leg).to_have_css('animation-play-state', 'paused')
            expect(wheel).to_have_css('animation-play-state', 'running')

            state['measurements']['speed']['value'] = 0
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Kein Treten gemeldet · Keine Bewegung gemeldet')
            expect(leg).to_have_css('animation-play-state', 'paused')
            expect(wheel).to_have_css('animation-play-state', 'paused')

            state['measurements']['cadence'].update(value=80, available=True, stale=True)
            state['measurements']['speed'].update(value=22, available=False, stale=True)
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Keine aktuellen Bewegungsdaten')
            expect(leg).to_have_css('animation-play-state', 'paused')
            expect(wheel).to_have_css('animation-play-state', 'paused')

            state['measurements']['cadence'].update(value=80, available=True, stale=False)
            state['measurements']['speed'].update(value=22, available=True, stale=False, quality='device_reported_unverified')
            state['mode'] = 'daum'
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Geschwindigkeit ungeprüft')
            page.emulate_media(reduced_motion='reduce')
            expect(leg).to_have_css('animation-name', 'none')
            expect(wheel).to_have_css('animation-name', 'none')
            page.emulate_media(reduced_motion='no-preference')
            state['paused'] = True
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Pausiert')
            expect(leg).to_have_css('animation-play-state', 'paused')
            expect(wheel).to_have_css('animation-play-state', 'paused')
            sockets[-1].close()
            expect(status).to_contain_text('Serververbindung fehlt')
            assert not errors, errors
            print('Ride animation OK: pedaling, coasting, stale data, unverified speed, pause, offline and reduced motion.')
        finally:
            browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve', action='store_true')
    args = parser.parse_args()
    base, parsed = safe_url(os.environ.get('BIKE_TEST_URL', 'http://127.0.0.1:8051'))
    with isolated_server(base, parsed, args.serve):
        run(base)
