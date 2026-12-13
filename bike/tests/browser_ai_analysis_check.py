"""Exercise the KI-Coach with mocked responses only; no training data leaves the browser.

Start npm run dev -- --port 5173 from bike/frontend, then run this script from bike/.
"""
import os
from playwright.sync_api import expect, sync_playwright

base = os.environ.get('BIKE_FRONTEND_TEST_URL', 'http://127.0.0.1:5173')
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 800, 'height': 850})
    page.route('**/api/**', lambda route: route.abort())
    page.goto(base)
    page.evaluate('''async () => {
      const {createApp, reactive} = await import('/node_modules/.vite/deps/vue.js');
      const {TrainingCoach} = await import('/src/workout-library.ts');
      document.body.innerHTML = '<div id="coach-test"></div>';
      window.calls=[]; window.failNext=false;
      window.testState=reactive({userId:1, disabled:false, plans:[], rides:[
        {id:21,mode:'daum',activity_type:'indoor_cycling',plan_name:'Meine Fahrt',started_at:'2026-12-01T10:00:00Z'},
        {id:22,mode:'demo',activity_type:'indoor_cycling',plan_name:'Demo',started_at:'2026-12-02T10:00:00Z'}
      ]});
      const request=async (path, body)=>{
        window.calls.push({path,body});
        if(path==='coach/config') return {external_available:true,disclosure:'Hinweis Vorschlag',analysis_disclosure:'Hinweis Auswertung'};
        if(path==='coach/context') return {summary:'Kontext'};
        if(path==='catalog') return {power_limits:{minimum:25,maximum:400}};
        if(path==='coach/analyze') {if(window.failNext){window.failNext=false;throw new Error('Dienst nicht erreichbar');}return {ride_id:21,analysis:'Das war deine Fahrt.',limitations:['Orientierung']};}
        if(path==='coach/suggest') {if(window.failNext){window.failNext=false;throw new Error('Dienst nicht erreichbar');}return {proposal:{name:'Beispiel',source:'ai',steps:[{name:'Start',seconds:600,watts:50}]},proposal_token:'test',provider:body.provider};}
        throw new Error('Unerwartete Anfrage: '+path);
      };
      createApp({components:{TrainingCoach},setup:()=>({state:window.testState,request}),template:'<TrainingCoach v-bind="state" :request="request"/>'}).mount('#coach-test');
    }''')
    coach = page.locator('#coach-test')
    panel = coach.get_by_label('KI-Trainingsauswertung')
    expect(panel).to_contain_text('KI-Dienst eingerichtet.')
    expect(panel).to_contain_text('Hinweis Auswertung')
    expect(panel.get_by_label('Training auswählen').locator('option')).to_have_count(1)
    button = panel.get_by_role('button', name='KI-Auswertung anfordern')
    consent = panel.get_by_label('Ich stimme der beschriebenen Übertragung für diese Auswertung zu.')
    expect(button).to_be_disabled()
    consent.check()
    button.click()
    expect(panel).to_contain_text('Das war deine Fahrt.')
    expect(consent).not_to_be_checked()
    assert page.evaluate("window.calls.filter(c=>c.path==='coach/analyze').map(c=>c.body)") == [{'ride_id':21,'external_consent':True,'expected_user_id':1}]
    page.evaluate('window.failNext=true')
    consent.check()
    button.click()
    expect(coach.get_by_role('alert')).to_contain_text('Dienst nicht erreichbar')
    expect(consent).not_to_be_checked()
    privacy=coach.locator('details.coach-privacy')
    privacy.locator('summary').click()
    suggestConsent=privacy.get_by_label('Ich stimme der beschriebenen Übertragung für diesen Vorschlag zu.')
    suggest=privacy.get_by_role('button',name='Vorschlag beim KI-Dienst anfordern')
    expect(suggest).to_be_disabled()
    suggestConsent.check()
    suggest.click()
    expect(coach).to_contain_text('Beispiel')
    expect(suggestConsent).not_to_be_checked()
    page.evaluate('window.failNext=true')
    suggestConsent.check()
    suggest.click()
    expect(coach.get_by_role('alert')).to_contain_text('Dienst nicht erreichbar')
    expect(suggestConsent).not_to_be_checked()
    browser.close()
    print('Browser OK: Auswertungsauswahl, Zustimmungsgrenzen, Ergebnis, Fehler und Coach-Vorschlag.')
