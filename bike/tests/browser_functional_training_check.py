r"""Exercise the functional-training timer in an isolated browser.

Start Vite on loopback first; no backend, bike, external network or real audio
device is used. Example:
    npm.cmd --prefix frontend run dev -- --port 5187 --strictPort
    $env:BIKE_FRONTEND_TEST_URL='http://127.0.0.1:5187'
    .venv\Scripts\python.exe tests\browser_functional_training_check.py
"""
import os
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


base = os.environ.get('BIKE_FRONTEND_TEST_URL', 'http://127.0.0.1:5187')
url = urlsplit(base)
if url.scheme != 'http' or url.hostname not in ('localhost', '127.0.0.1') or not url.port:
    raise SystemExit('This test requires an isolated loopback Vite server.')

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 800, 'height': 850})
    api_writes = []
    page.on('request', lambda request: api_writes.append(request.url) if '/api/' in request.url and request.method != 'GET' else None)
    page.route('**/api/**', lambda route: route.abort())
    page.goto(base)
    phases = page.evaluate('''async () => {
      const {buildFunctionalPhases, functionalPhaseAt} = await import('/src/functional-training.ts');
      const settings = {warmupMinutes:5, exerciseSeconds:90, restSeconds:30,
        rounds:10, cooldownMinutes:5, exercisesEnabled:false, exercises:'', sound:true, restAfterLast:true};
      const phases = buildFunctionalPhases(settings);
      const at = ms => functionalPhaseAt(phases, ms);
      let invalidRejected = false;
      try { buildFunctionalPhases({...settings, rounds:0}); } catch { invalidRejected = true; }
      return {phases, start:at(0), afterWarmup:at(300000), afterExercise:at(390000),
        afterPause:at(420000), afterLongDelay:at(969000), end:at(1800000),
        noLastRest:buildFunctionalPhases({...settings,restAfterLast:false}), invalidRejected,
        ideas:buildFunctionalPhases({...settings, rounds:3, exercisesEnabled:true, exercises:'Squat\\nWall push-up'})};
    }''')
    assert len(phases['phases']) == 22
    assert [phase['kind'] for phase in phases['phases'][:4]] == ['warmup', 'work', 'rest', 'work']
    assert phases['phases'][-1]['kind'] == 'cooldown'
    assert sum(phase['durationSeconds'] for phase in phases['phases']) == 1800
    assert sum(phase['durationSeconds'] for phase in phases['noLastRest']) == 1770
    assert phases['start']['phase']['kind'] == 'warmup'
    assert phases['afterWarmup']['phase']['kind'] == 'work'
    assert phases['afterExercise']['phase']['kind'] == 'rest'
    assert phases['afterPause']['phase']['round'] == 2
    assert phases['afterLongDelay']['phase']['kind'] == 'work'
    assert phases['afterLongDelay']['phase']['round'] == 6
    assert phases['end']['complete']
    assert phases['invalidRejected']
    assert [phase['exercise'] for phase in phases['ideas'] if phase['kind'] == 'work'] == ['Squat', 'Wall push-up', 'Squat']
    page.clock.install()
    page.evaluate('''async () => {
      const {createApp, ref} = await import('/node_modules/.vite/deps/vue.js');
      const {FunctionalTraining} = await import('/src/functional-training.ts');
      localStorage.removeItem('functional-timer-settings');
      window.timerBeeps = [];
      window.timerGainPeaks = [];
      window.timerOutputConnections = 0;
      window.AudioContext = class {
        state = 'suspended'; currentTime = 0; destination = {};
        async resume() {this.state = 'running';}
        async close() {this.state = 'closed';}
        createOscillator() {return {frequency:{value:0},connect(){},start(){window.timerBeeps.push('tone');},stop(){}};}
        createGain() {const destination=this.destination;return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(value){if(value>.0001)window.timerGainPeaks.push(value);}},connect(target){if(target===destination)window.timerOutputConnections++;}};}
      };
      const root = document.createElement('div'); root.id = 'functional-test'; document.body.appendChild(root);
      window.showFunctional = ref(true);
      createApp({components:{FunctionalTraining},setup:()=>({show:window.showFunctional}),
        template:'<FunctionalTraining v-show="show" />'}).mount(root);
    }''')
    timer = page.locator('#functional-test')
    expect(timer).to_contain_text('von diesem Gerät')
    volume = timer.get_by_label('Signallautstärke', exact=True)
    expect(volume).to_have_value('100')
    # A test sound is synthesized in this browser and reaches its own audio
    # destination. The mocked node records the effective gain, not real sound.
    volume.evaluate("n=>{n.value='50';n.dispatchEvent(new Event('input',{bubbles:true}));}")
    timer.get_by_role('button', name='Ton testen', exact=True).click()
    page.wait_for_function('window.timerGainPeaks.length > 0')
    assert abs(page.evaluate('window.timerGainPeaks.at(-1)') - .06) < 1e-8
    assert page.evaluate('window.timerOutputConnections') >= 1
    assert page.evaluate("JSON.parse(localStorage.getItem('functional-timer-settings')).soundVolume") == 50
    volume.evaluate("n=>{n.value='0';n.dispatchEvent(new Event('input',{bubbles:true}));}")
    before_zero = page.evaluate('window.timerBeeps.length')
    timer.get_by_role('button', name='Ton testen', exact=True).click()
    expect(timer.get_by_role('status').first).to_contain_text('0 %')
    assert page.evaluate('window.timerBeeps.length') == before_zero
    volume.evaluate("n=>{n.value='50';n.dispatchEvent(new Event('input',{bubbles:true}));}")
    for label, value in [('Aufwärmen in Minuten','0'), ('Übung in Sekunden','3'),
                         ('Pause in Sekunden','2'), ('Anzahl Runden','2'), ('Cool-down in Minuten','0')]:
        timer.get_by_label(label, exact=True).fill(value)
    expect(timer.get_by_text('Gesamtdauer:', exact=False)).to_contain_text('00:10')
    before_start = page.evaluate('window.timerBeeps.length')
    timer.get_by_role('button', name='Timer starten', exact=True).click()
    expect(timer.get_by_role('heading', name='Übung', exact=True)).to_be_visible()
    expect(timer.get_by_label('Verbleibende Zeit')).to_have_text('00:03')
    expect(timer.get_by_role('status').first).to_contain_text('Ton aktiviert')
    assert page.evaluate('window.timerBeeps.length') > before_start

    # A long scheduler delay crosses a phase boundary in a single jump.
    page.clock.fast_forward(4000)
    expect(timer.get_by_role('heading', name='Pause', exact=True)).to_be_visible()
    expect(timer.get_by_label('Verbleibende Zeit')).to_have_text('00:01')
    timer.get_by_role('button', name='Timer pausieren', exact=True).click()
    page.clock.fast_forward(10000)
    expect(timer.get_by_label('Verbleibende Zeit')).to_have_text('00:01')
    timer.get_by_role('button', name='Timer fortsetzen', exact=True).click()
    page.clock.fast_forward(2000)
    expect(timer.get_by_role('heading', name='Übung', exact=True)).to_be_visible()
    expect(timer.get_by_text('Runde 2 von 2', exact=True)).to_be_visible()
    timer.get_by_label('Signaltöne').uncheck()
    before_mute = page.evaluate('window.timerBeeps.length')
    # Hide the component like a navigation change; its mounted timer continues.
    page.evaluate('window.showFunctional.value = false')
    page.clock.fast_forward(8000)
    page.evaluate('window.showFunctional.value = true')
    expect(timer.get_by_role('heading', name='Training abgeschlossen')).to_be_visible()
    assert page.evaluate('window.timerBeeps.length') == before_mute
    timer.get_by_role('button', name='Timer zurücksetzen', exact=True).click()
    expect(timer.get_by_role('button', name='Timer starten', exact=True)).to_be_visible()
    expect(timer.get_by_label('Signaltöne')).not_to_be_checked()
    expect(timer.get_by_role('button', name='Ton testen', exact=True)).to_be_disabled()
    settings = page.evaluate("JSON.parse(localStorage.getItem('functional-timer-settings'))")
    assert settings['rounds'] == 2 and settings['exerciseSeconds'] == 3 and settings['sound'] is False and settings['soundVolume'] == 50
    timer.get_by_role('button', name='Timer starten', exact=True).click()
    page.clock.fast_forward(6000)
    assert page.evaluate('window.timerBeeps.length') == before_mute
    timer.get_by_role('button', name='Timer zurücksetzen', exact=True).click()
    page.evaluate('''async () => {
      const {createApp} = await import('/node_modules/.vite/deps/vue.js');
      const {FunctionalTraining} = await import('/src/functional-training.ts');
      const root=document.createElement('div');root.id='persisted-test';document.body.appendChild(root);
      createApp({components:{FunctionalTraining},template:'<FunctionalTraining />'}).mount(root);
    }''')
    persisted = page.locator('#persisted-test')
    expect(persisted.get_by_label('Signallautstärke', exact=True)).to_have_value('50')
    expect(persisted.get_by_label('Signaltöne')).not_to_be_checked()
    assert not api_writes, api_writes

    # Check the real application shell at the actual Pi touchscreen size. All
    # service data and audio are simulated; no physical bike is contacted.
    app = browser.new_page(viewport={'width': 800, 'height': 480})
    app.add_init_script('''(() => {
      localStorage.removeItem('functional-timer-settings');
      window.WebSocket = class {
        constructor() {setTimeout(()=>this.onmessage?.({data:JSON.stringify({mode:'daum',connected:true,user_id:1,
          running:false,target:100,history:[],measurements:{},zwift:'Aus'})}),0);}
        close() {}
      };
      window.AudioContext = class {
        state='running';currentTime=0;destination={};async resume(){} async close(){}
        createOscillator(){return {frequency:{value:0},connect(){},start(){},stop(){}};}
        createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}};}
      };
    })()''')
    def mock_api(route):
        name = urlsplit(route.request.url).path.removeprefix('/api/')
        body = {'session': {'active_user_id':1,'users':[{'id':1,'name':'Standard'}],
                            'plans':[],'rides':[],'profile':{}},
                'config':{'product_name':'Fitness-Cockpit'},
                'power-settings':{'available':False,'enabled':False}}.get(name, {})
        route.fulfill(json=body)
    app.route('**/api/**', mock_api)
    app.goto(base + '/#/functional')
    panel = app.get_by_label('Funktionales Training', exact=True)
    expect(panel).to_be_visible()
    panel.get_by_role('button', name='Timer starten', exact=True).click()
    pause = panel.get_by_role('button', name='Timer pausieren', exact=True)
    digits = panel.get_by_label('Verbleibende Zeit', exact=True)
    expect(pause).to_be_visible()
    app.wait_for_timeout(300)
    geometry = {'timer': digits.bounding_box(), 'pause': pause.bounding_box()}
    for name, box in geometry.items():
        assert box and 0 <= box['y'] and box['y'] + box['height'] <= 480, (name, geometry)
    assert geometry['timer']['height'] >= 44 and geometry['pause']['height'] >= 44, geometry
    app.evaluate("location.hash = '#/training'")
    expect(panel).to_be_hidden()
    app.evaluate("location.hash = '#/functional'")
    expect(panel).to_be_visible()
    expect(pause).to_be_visible()
    pause.click()
    expect(panel.get_by_role('button', name='Timer fortsetzen', exact=True)).to_be_visible()
    app.set_viewport_size({'width': 390, 'height': 844})
    assert app.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    nav = app.locator('aside nav')
    labels = ['Training', 'Trainingskatalog', 'KI-Coach', 'Historie', 'Funktional', 'Planer', 'Strecken', 'Verbindungen']
    assert nav.locator('button').count() == len(labels)
    for label in labels:
        item = nav.get_by_role('button', name=label, exact=True)
        item.scroll_into_view_if_needed()
        box = item.bounding_box()
        assert box and box['width'] >= 44 and box['height'] >= 44, (label, box)
        item.click()
        expect(item).to_have_class(__import__('re').compile(r'\bactive\b'))
        assert app.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), label
    nav.get_by_role('button', name='Funktional', exact=True).click()
    expect(panel).to_be_visible()
    expect(panel.get_by_role('button', name='Timer fortsetzen', exact=True)).to_be_visible()
    app.close()
    browser.close()
    print('Browser OK: 90/30 × 10, pause, local audio, volume, mute, persistence, Pi 800×480 and mobile navigation 390×844.')
