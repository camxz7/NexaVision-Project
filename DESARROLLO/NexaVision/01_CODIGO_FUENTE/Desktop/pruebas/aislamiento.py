"""Dos pruebas de aislamiento con una cámara sintética y recursos del paquete."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import base64
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('foto',type=Path)
parser.add_argument('--chromium')
args=parser.parse_args()
web=Path(__file__).resolve().parents[1]/'web'
root='http://127.0.0.1:8612/'
mime={'.wasm':'application/wasm','.task':'application/octet-stream','.js':'text/javascript',
      '.mjs':'text/javascript','.html':'text/html; charset=utf-8','.css':'text/css'}
external=[]
writes=[]
resources=[]
errors=[]


def intercept(route):
    req=route.request
    if not req.url.startswith(root):
        external.append(urlsplit(req.url).hostname)
        return route.abort()
    if req.method!='GET':
        writes.append(req.method)
        return route.abort()
    f=(web/(urlsplit(req.url).path.strip('/') or 'index.html')).resolve()
    if web not in f.parents or not f.is_file():
        return route.abort()
    resources.append(f.name)
    route.fulfill(path=str(f),content_type=mime[f.suffix])


with sync_playwright() as playwright:
    b=playwright.chromium.launch(executable_path=args.chromium,args=[
        '--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--enable-webgl'])
    ctx=b.new_context(service_workers='block')
    ctx.route('**/*',intercept)
    page=ctx.new_page()
    page.on('websocket',lambda ws:external.append('WebSocket'))
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(root)
    page.evaluate("""async encoded=>{
      const im=new Image();
      im.src='data:image/jpeg;base64,'+encoded;
      await im.decode();
      const c=document.createElement('canvas');c.width=480;c.height=480;
      const g=c.getContext('2d');
      window.draw=()=>g.drawImage(im,0,0,480,480);
      draw();window.late=true;window.sources=[];
      navigator.mediaDevices.getUserMedia=async config=>{
        if(config.audio!==false)throw Error('Audio inesperado');
        const stream=c.captureStream(15);sources.push(stream);
        if(late)await new Promise(resolve=>window.allow=resolve);
        return stream;
      };
    }""",base64.b64encode(args.foto.read_bytes()).decode())
    for trial in range(10):
        page.click('#camera')
        page.wait_for_function("typeof window.allow==='function'")
        page.click('#stop')
        page.evaluate("window.allow();window.allow=null;draw()")
        page.wait_for_function("sources.every(s=>s.getTracks().every(t=>t.readyState==='ended'))")
        assert page.is_disabled('#stop')
        assert page.inner_text('#hands')=='—'
        assert page.evaluate("document.querySelector('video').srcObject===null")
    assert not any(name.endswith('.task') for name in resources)
    print('1. OK. Diez permisos tardíos. Diez pistas cerradas, cero sesiones reactivadas.',flush=True)
    page.evaluate("window.late=false;window.timer=setInterval(draw,80)")
    page.click('#camera')
    page.wait_for_function("document.querySelector('#hands').textContent.includes('Victoria')",timeout=30000)
    page.uncheck('#fast')
    page.wait_for_function("document.querySelector('#body').textContent==='Sin postura clara'",timeout=25000)
    page.check('#extended')
    page.wait_for_function("document.querySelector('#hands').textContent.includes('Tijera')",timeout=12000)
    page.click('#stop')
    page.evaluate('clearInterval(timer)')
    assert page.evaluate("sources.every(s=>s.getTracks().every(t=>t.readyState==='ended'))")
    assert len(set(name for name in resources if name.endswith('.task')))==3
    assert not external and not writes and not errors,(external,writes,errors)
    print('2. OK. Tres modelos cargados localmente. Victoria y tijera reconocidas.')
    print('Solicitudes externas o WebSocket observados:',len(external),'Peticiones distintas de GET:',len(writes),'Errores:',len(errors))
    b.close()
