"""Evalúa las categorías comunes al ejemplo RPS y al clasificador de MediaPipe."""
from collections import Counter
from pathlib import Path
import sys
import csv
import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision

ROOT = Path(__file__).resolve().parent
TRUTH = {'paper':'Open_Palm','rock':'Closed_Fist','scissors':'Victory','none':'None'}
if __name__ == '__main__':
    folder = Path(sys.argv[1])
    opts = vision.GestureRecognizerOptions(base_options=mp.tasks.BaseOptions(
        model_asset_buffer=(ROOT/'web/models/gesture_recognizer.task').read_bytes()), num_hands=2)
    with vision.GestureRecognizer.create_from_options(opts) as model, open(
            'resultados.csv','w',newline='',encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['grupo','imagen','prediccion','puntuacion','manos'])
        for group, expected in TRUTH.items():
            counts = Counter()
            for path in sorted((folder/group).glob('*.jpg')):
                im = cv2.imread(str(path))
                if im is None:
                    raise ValueError(path)
                im = cv2.resize(im, None, fx=800/max(im.shape), fy=800/max(im.shape))
                rgb = cv2.cvtColor(im,cv2.COLOR_BGR2RGB)
                pred = model.recognize(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb))
                choices = [row[0] for row in pred.gestures if row and row[0].category_name!='None']
                best = max(choices,key=lambda x:x.score,default=None)
                name, score = (best.category_name,best.score) if best else ('None',0)
                writer.writerow([group,path.name,name,round(score,5),len(pred.hand_landmarks)])
                counts[name if score>=.55 else 'None']+=1
            print(group,expected,sum(counts.values()),dict(counts),flush=True)
