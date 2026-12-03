r"""Exercise pulse status and connection controls on an isolated demo server.

Run with: .venv\Scripts\python tests/browser_pulse_check.py --serve
The WebSocket and pulse requests are synthetic; no BLE device is accessed.
"""
import argparse
import copy
import json
import os

from playwright.sync_api import expect, sync_playwright
from browser_cockpit_check import isolated_server, safe_url


def run(base):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='msedge', headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        errors, sockets = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        try:
            state = page.request.get(base + '/api/state').json()
            assert state['mode'] == 'demo' and not state['running']
            state = copy.deepcopy(state)
            state.update(running=True, paused=False, session_state='running',
                         session_id='pulse-browser-test', hr_connected=False,
                         hr_fresh=False, hr_reconnecting=False, heart_rate=None)
            def socket_handler(socket):
                sockets.append(socket)
                socket.send(json.dumps(state))
            page.route_web_socket('**/ws', socket_handler)
            page.add_init_script("""(() => {
              const original = window.fetch;
              window.pulseCalls = [];
              window.fetch = (url, options) => {
                if (String(url).endsWith('/api/hr/connect-auto')) {
                  window.pulseCalls.push('auto');
                  return new Promise(resolve => { window.finishPulse = () => resolve(new Response(JSON.stringify({sensors:[{address:'a',name:'Gurt A'},{address:'b',name:'Gurt B'}],needs_sensor_choice:true,message:'Bitte auswählen'}), {status:200,headers:{'Content-Type':'application/json'}})); });
                }
                if (String(url).endsWith('/api/hr/connect')) {
                  window.pulseCalls.push(JSON.parse(options.body).address);
                  return Promise.resolve(new Response('{}',{status:200,headers:{'Content-Type':'application/json'}}));
                }
                return original(url, options);
              };
            })()""")
            page.goto(base + '/#/training')
            status = page.locator('.cockpit-metrics article').filter(has_text='HERZFREQUENZ')
            expect(status).to_contain_text('Nicht verbunden')
            state['connections']['hr'] = {'status': 'connecting'}
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Suche / Verbindung läuft')
            state['connections']['hr'] = {'status': 'disconnected'}
            sockets[-1].send(json.dumps(state))
            page.get_by_role('button', name='Pulsgurt verbinden', exact=True).first.click()
            dialog = page.get_by_role('dialog', name='Pulsgurt verbinden')
            expect(dialog).to_contain_text('wird gesucht oder verbunden')
            dialog.get_by_role('button', name='Schließen').click()
            expect(page.get_by_role('button', name='Training beenden')).to_be_enabled()
            expect(page.get_by_role('button', name='Pause', exact=True)).to_be_enabled()
            page.evaluate('window.finishPulse()')
            expect(page.get_by_role('button', name='Pulsgurt verbinden', exact=True).first).to_be_enabled()
            page.get_by_role('button', name='Pulsgurt verbinden', exact=True).first.click()
            # A second click can start a new search; finish that one as well.
            page.evaluate('window.finishPulse()')
            expect(dialog.get_by_role('button', name='Gurt A', exact=False)).to_be_visible()
            dialog.get_by_role('button', name='Gurt B', exact=False).click()
            assert page.evaluate('window.pulseCalls.includes("b")')
            state.update(hr_connected=True, hr_fresh=True, heart_rate=135)
            state['measurements']['heart_rate'].update(value=135, available=True, stale=False)
            sockets[-1].send(json.dumps(state))
            expect(dialog).to_contain_text('Verbunden · frisches Signal')
            dialog.get_by_role('button', name='Schließen').click()
            expect(status).to_contain_text('Verbunden · frisches Signal')
            expect(status).to_contain_text('135')
            state.update(hr_fresh=False, heart_rate=None)
            state['measurements']['heart_rate'].update(value=None, available=False, stale=True)
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Verbunden · kein frisches Signal')
            state.update(hr_connected=False, hr_reconnecting=True)
            sockets[-1].send(json.dumps(state))
            expect(status).to_contain_text('Verbindung wird wiederhergestellt')
            sockets[-1].close()
            expect(status).to_contain_text('Server getrennt · Status unbekannt')
            assert not errors, errors
            print('Pulse browser OK: live status, stale signal, reconnect, server loss, sensor choice and controls during search.')
        finally:
            browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve', action='store_true')
    args = parser.parse_args()
    base, parsed = safe_url(os.environ.get('BIKE_TEST_URL', 'http://127.0.0.1:8047'))
    with isolated_server(base, parsed, args.serve):
        run(base)
