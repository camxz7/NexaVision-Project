"""Pruebas de cámara sintética. Uso: python pruebas/navegador.py victory.jpg [--chromium RUTA]"""
import argparse
import base64
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ap=argparse.ArgumentParser()
ap.add_argument('photo',type=Path)
ap.add_argument('--chromium')
args=ap.parse_args()
assets=Path(__file__).resolve().parents[1]/'web'
mime={'.wasm':'application/wasm','.task':'application/octet-stream','.js':'text/javascript',
      '.mjs':'text/javascript','.html':'text/html; charset=utf-8','.css':'text/css'}
broken=[False]
def local(route):
    path=assets/(urlsplit(route.request.url).path.strip('/') or 'index.html')
    if broken[0] and path.name=='gesture_recognizer.task':
        return route.fulfill(status=503,body='modelo no disponible')
    if path.is_file() and assets in path.resolve().parents:
        return route.fulfill(path=str(path),content_type=mime[path.suffix])
    route.abort()

with sync_playwright() as p:
    b=p.chromium.launch(executable_path=args.chromium,args=['--enable-unsafe-swiftshader',
        '--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-webgl'])
    page=b.new_page(viewport={'width':410,'height':810})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',local)
    page.goto('http://127.0.0.1:8612/')
    page.evaluate("""async encoded=>{
     const img=new Image();img.src='data:image/jpeg;base64,'+encoded;await img.decode();
     const canvas=document.createElement('canvas');canvas.width=640;canvas.height=640;
     const g=canvas.getContext('2d');
     window.draw=(x,y)=>{
       g.fillStyle='#151515';g.fillRect(0,0,640,640);
       g.drawImage(img,130+x,130+y,380,380);
     };
     draw(0,0);
     window.out=[];
     new MutationObserver(()=>out.push([document.querySelector('#motion').textContent,
       document.querySelector('#hands').textContent])).observe(document.querySelector('#motion'),{childList:true});
     navigator.mediaDevices.getUserMedia=async()=>{
       if(window.deny)throw new DOMException('denegado','NotAllowedError');
       window.live=canvas.captureStream(25);setTimeout(()=>draw(0,0),150);setTimeout(()=>draw(0,0),350);
       return live;
     };
     window.move=async (dx,dy,frames)=>{
       out.length=0;
       for(let i=0;i<frames;i++){
        draw(dx*i/(frames-1),dy*i/(frames-1));
        await new Promise(r=>setTimeout(r,80));
       }
       return [...new Set(out.map(row=>row[0]))]
     };
    }""",base64.b64encode(args.photo.read_bytes()).decode())
    page.evaluate("window.deny=true")
    page.click('#camera')
    page.wait_for_function("document.querySelector('#hint').textContent.includes('denegado')")
    page.evaluate("window.deny=false")
    print('OK permiso denegado')
    broken[0]=True
    page.click('#camera')
    page.wait_for_function("document.querySelector('#hint').textContent.includes('No se pudo')",timeout=18000)
    assert page.evaluate("live.getTracks()[0].readyState")== 'ended'
    print('OK fallo de modelo y cámara liberada')
    broken[0]=False
    page.click('#camera')
    page.evaluate("window.tick=setInterval(()=>draw(0,0),90)")
    page.wait_for_function("document.querySelector('#hands').textContent.includes('Victoria')",timeout=20000)
    page.evaluate("clearInterval(tick)")
    print('OK recuperación del modelo sin recargar')
    cases=[(150,0,'derecha'),(-150,0,'izquierda'),(0,-150,'arriba'),(0,150,'abajo'),(0,0,'quieta')]
    failures=[]
    for frames in (12,24):
        for dx,dy,want in cases:
            page.evaluate("draw(0,0);window.tick=setInterval(()=>draw(0,0),90)")
            page.wait_for_timeout(1150)
            page.evaluate("clearInterval(tick)")
            results=page.evaluate('([x,y,n])=>move(x,y,n)',[dx,dy,frames])
            labels=[s for s in results if s.startswith(('Mano','Cabeza','Cuerpo'))]
            ok=(any(want in s for s in labels) and all(want in s for s in labels)) if want!='quieta' else not labels
            print(frames,want,results,ok,flush=True)
            if not ok:failures.append((frames,want,results))
    page.wait_for_timeout(2300)
    print("Sin señal",page.inner_text("#hint"))
    assert page.inner_text("#hands")=="—"
    page.evaluate("window.tick=setInterval(()=>draw(0,0),90)")
    page.wait_for_function("document.querySelector('#hands').textContent.includes('Victoria')",timeout=6000)
    page.evaluate("clearInterval(tick)")
    print("OK pérdida y recuperación de señal")
    page.evaluate("window.tick=setInterval(()=>draw(0,0),90)")
    page.check('#zoom')
    assert not page.is_checked('#fast')
    page.wait_for_function("!document.querySelector('#body').textContent.includes('pausa')",timeout=20000)
    page.check('#fast')
    assert not page.is_checked('#zoom')
    page.wait_for_function("document.querySelector('#body').textContent.includes('pausa')",timeout=10000)
    page.check('#extended')
    page.wait_for_function("document.querySelector('#hands').textContent.includes('Tijera')",timeout=10000)
    page.uncheck('#extended')
    page.wait_for_function("document.querySelector('#hands').textContent.includes('Victoria')",timeout=10000)
    print("OK alternancia de zoom, manos, cuerpo y señales")
    page.evaluate('clearInterval(tick)')
    page.evaluate("live.getTracks()[0].dispatchEvent(new Event('ended'))")
    page.wait_for_function("document.querySelector('#stop').disabled")
    assert page.inner_text('#hands')=='—'
    print('OK fin de pista y limpieza')
    for i in range(3):
        page.click('#camera')
        page.evaluate('draw(0,0)')
        page.wait_for_function("document.querySelector('#hint').textContent.includes('En vivo')")
        page.click('#stop')
        assert page.evaluate("live.getVideoTracks()[0].readyState==='ended'")
    print('OK tres ciclos de inicio y parada')
    print('Excepciones',errors,'Fallos',failures)
    b.close()
    assert not errors and not failures
