"""Pruebas reproducibles de interfaz con Chromium y cámara simulada."""
from pathlib import Path
from subprocess import Popen, PIPE
from playwright.sync_api import sync_playwright
import sys, re
root=Path(__file__).resolve().parents[1]
server=Popen([sys.executable,str(root/'01_CODIGO_FUENTE/Desktop/puente.py'),'--no-browser'],stdout=PIPE,text=True)
try:
    url=re.search(r'http://127\.0\.0\.1:\d+',server.stdout.readline()).group()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
        for width in (320,390,768,1280):
            page=browser.new_page(viewport={'width':width,'height':900})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            assert page.title().startswith('NexaVision')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            for selector in ('#camera','#share','#file','#stop','#dedos','#brazos','#cuerpo','#lighting','#performance','#fast','#reset','#lines','#zoom','#extended'):
                assert page.locator(selector).count()==1,selector
            assert page.locator('#stop').is_disabled()
            for selector in ('#dedos','#brazos','#cuerpo','#zoom','#extended'):
                page.check(selector); assert page.is_checked(selector);page.uncheck(selector)
            page.check('#fast'); assert not page.is_checked('#facial')
            page.check('#brazos'); assert not page.is_checked('#fast')
            page.select_option('#lighting','low');assert page.locator('#lighting').input_value()=='low'
            page.locator('summary').first.click();assert page.locator('details').first.get_attribute('open') is not None
            assert not errors, errors
            print(f'OK {width}px: navegación, controles, ayuda y sin desbordamiento',flush=True)
            if width==390:
                page.screenshot(path=str(root/'03_PRUEBAS/interfaz-movil.png'),full_page=True)
            if width==1280:
                page.screenshot(path=str(root/'03_PRUEBAS/interfaz-escritorio.png'),full_page=True)
                page.check('#fast');page.click('#camera')
                page.wait_for_function("document.querySelector('#hint').textContent.startsWith('En vivo')",timeout=25000)
                assert not page.locator('#stop').is_disabled()
                page.click('#stop');assert page.locator('#stop').is_disabled()
                assert not errors,errors
                print('OK cámara simulada: iniciar inferencia MediaPipe y detener',flush=True)
            page.close()
        browser.close()
finally:
    server.terminate();server.wait()
