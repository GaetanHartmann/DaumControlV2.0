"""Check time-marker values against a running Vite frontend; no bike is contacted.

Start `npm run dev` in bike/frontend, then run this script from bike/.
"""
import os
import re

from playwright.sync_api import expect, sync_playwright


base = os.environ.get('BIKE_FRONTEND_TEST_URL', 'http://127.0.0.1:5173')
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 800, 'height': 480})
    page.goto(base)
    page.evaluate('''async () => {
      const {createApp, reactive} = await import('/node_modules/.vite/deps/vue.js');
      const {WorkoutTimeline} = await import('/src/training-ui.ts');
      localStorage.removeItem('studio-marker-power');
      localStorage.removeItem('studio-marker-pulse');
      const root = document.createElement('div');
      root.id = 'marker-test';
      document.body.appendChild(root);
      window.markerState = reactive({live: true, power: null, reportedPower: 126, heartRate: null});
      createApp({components: {WorkoutTimeline}, setup: () => ({state: window.markerState}),
        template: `<WorkoutTimeline v-bind="state"/>`}).mount(root);
      root.querySelector('svg').style.setProperty('height', '80px', 'important');
    }''')
    timeline = page.locator('#marker-test .workout-timeline')
    expect(timeline).to_have_class(re.compile('timeline-short'))
    expect(timeline.get_by_label('Watt am Zeitmarker')).to_be_checked()
    expect(timeline.locator('.marker-values')).to_contain_text('Gerät: 126 W')
    page.evaluate('window.markerState.power = 130')
    expect(timeline.locator('.marker-values')).to_contain_text('130 W')
    expect(timeline.locator('.marker-values')).not_to_contain_text('Gerät:')
    page.evaluate('window.markerState.live = false')
    expect(timeline.locator('.marker-values')).to_contain_text('W: —')
    timeline.get_by_label('Puls am Zeitmarker').check()
    expect(timeline.locator('.marker-values')).to_contain_text('Puls: —')
    timeline.get_by_label('Watt am Zeitmarker').uncheck()
    expect(timeline.locator('.marker-values')).not_to_contain_text('W:')
    assert page.evaluate("localStorage.getItem('studio-marker-power')") == 'false'
    browser.close()
    print('Browser OK: compact marker, Daum-reported and measured watts, stale values, preferences.')
