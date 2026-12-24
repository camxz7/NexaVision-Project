"""Extrae resultados de prueba en memoria y los envía a Node para evaluar las reglas."""
from pathlib import Path
from motor import Engine
import sys,json,cv2
import mediapipe as mp
from motor import points
folder=Path(sys.argv[1])
model=Engine(Path(__file__).resolve().parent/'web/models')
for group in ['rock','paper','scissors','none']:
 for path in sorted((folder/group).glob('*.jpg')):
    im=cv2.imread(str(path))
    im=cv2.resize(im,None,fx=800/max(im.shape),fy=800/max(im.shape))
    pred=model.hands.recognize(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))
    h=[dict(p=points(p),name=g[0].category_name,score=g[0].score) for p,g in zip(pred.hand_landmarks,pred.gestures) if g]
    print(json.dumps([group,path.name,h]))
model.close()
