"""Comprueba el menú contra el servidor Puente con imágenes de MediaPipe."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
url,folder,chrome=sys.argv[1:]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=chrome,args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 page=b.new_page()
 errors=[]
 page.on('pageerror',lambda exc:errors.append(str(exc)))
 for width,mode in [(1150,'?motor=python'),(390,'')]:
  page.set_viewport_size({'width':width,'height':900})
  page.goto(url+mode)
  page.check('#dedos')
  def load(name):
   page.set_input_files('#pick',str(Path(folder)/(name+'.jpg')))
   page.wait_for_function("document.querySelector('#hint').textContent==='Imagen de prueba'",timeout=30000)
  load('victory')
  text=page.inner_text('#detalle')
  print(width,text,flush=True)
  assert all(s in text for s in ['Pulgar','Índice','Medio','Anular','Meñique'])
  page.uncheck('#dedos')
  assert page.is_hidden('#detalle')
  page.check('#brazos')
  if not mode:assert not page.is_checked('#fast')
  page.check('#cuerpo')
  load('pose')
  text=page.inner_text('#detalle')
  print(width,text,flush=True)
  assert all(s in text for s in ['°','Caderas','Rodillas','Tobillos','Talones','Pies'])
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.screenshot(path='menu'+str(width)+'.png',full_page=True)
  page.click('#stop')
  assert page.is_hidden('#detalle')
  if not mode:
   page.check('#fast')
   assert not page.is_checked('#brazos') and not page.is_checked('#cuerpo')
   page.click('#camera')
   page.wait_for_function("document.querySelector('#body').textContent.includes('pausa')",timeout=20000)
   page.check('#brazos')
   page.wait_for_function("document.querySelector('#detalle').textContent.includes('Brazos')",timeout=20000)
   page.check('#cuerpo')
   page.check('#dedos')
   page.wait_for_function("document.querySelector('#detalle').textContent.includes('Rodillas')")
   page.click('#stop')
   assert page.is_hidden('#detalle')
 assert not errors,errors
 print('OK · 2 tamaños, 2 motores, 3 modos y cámara simulada')
 b.close()
