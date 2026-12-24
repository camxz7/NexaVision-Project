"""Prueba el visor con la partición de reserva creada por entrenar.py."""
import argparse
import json
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder',type=Path)
parser.add_argument('url',help='URL impresa por puente.py')
parser.add_argument('--archivo',type=Path,default=Path('reserva.json'))
parser.add_argument('--chromium',default=None)
args=parser.parse_args()
labels={'rock':'Piedra','paper':'Papel','scissors':'Tijera','none':'Ninguna'}
counter=Counter()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=args.chromium,
        args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    page=b.new_page()
    page.goto(args.url)
    page.check('#extended')
    for group,name,_ in json.loads(args.archivo.read_text()):
        page.set_input_files('#pick',str(args.folder/group/name))
        page.wait_for_function("document.querySelector('#hint').textContent==='Imagen de prueba'",timeout=15000)
        label=page.locator('#hands').inner_text()
        if label in ('Sin manos detectadas','Mano sin gesto claro'):
            label='Ninguna'
        counter[(labels[group],label)]+=1
        page.evaluate('document.querySelector("#stop").click()')
    print(counter)
    print('Aciertos',sum(n for (a,b_),n in counter.items() if a==b_),'de',sum(counter.values()))
    b.close()
