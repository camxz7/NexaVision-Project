import sys,threading,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import monitor
from sensores.enlace import windows
from playwright.sync_api import sync_playwright, expect
data=monitor.Inputs()
def delayed():
 time.sleep(.5)
 return windows('Señal : 94%')
data.meter.reader=delayed
with monitor.make_server(data) as server:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None)
  page=b.new_page(viewport={'width':390,'height':840})
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://'+server.addr)
  assert page.inner_text('#modo')=='EN PAUSA'
  print('OK 1 · inicio inactivo')
  page.click('#real')
  page.wait_for_timeout(100)
  page.click('#stop')
  page.wait_for_timeout(700)
  assert page.inner_text('#valor')=='—' and page.inner_text('#modo')=='EN PAUSA'
  print('OK 2 · respuesta tardía descartada')
  for _ in range(12):
   page.evaluate("document.querySelector('#real').click();document.querySelector('#demo').click()")
  expect(page.locator('#estado')).to_contain_text('simulado')
  assert page.inner_text('#modo')=='SIMULACIÓN'
  assert page.inner_text('#valor')!='94 %'
  print('OK 3 · doce cambios rápidos')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print('OK 4 · ancho móvil')
  page.click('#real')
  expect(page.locator('#valor')).to_have_text('94 %',timeout=5000)
  print('OK 5 · lectura local simulada')
  data.meter.reader=lambda:windows('desconectado')
  expect(page.locator('#valor')).to_have_text('—',timeout=5000)
  print('OK 6 · desconexión sin valor residual')
  data.meter.reader=lambda:windows('Signal : 72%')
  expect(page.locator('#valor')).to_have_text('72 %',timeout=5000)
  print('OK 7 · recuperación')
  page.click('#stop')
  assert page.inner_text('#rango')=='Sin muestras' and not errors,errors
  print('OK 8 · limpieza y cero excepciones')
  b.close()
 server.shutdown()
