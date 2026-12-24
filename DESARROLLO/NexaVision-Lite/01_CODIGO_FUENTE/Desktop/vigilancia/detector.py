"""Detector de personas y animales basado en NanoDet de OpenCV Zoo (Apache 2.0)."""
from pathlib import Path
import cv2
import numpy as np

CLASES = {0:'Persona',14:'Ave',15:'Gato',16:'Perro',17:'Caballo',18:'Oveja',
          19:'Vaca',20:'Elefante',21:'Oso',22:'Cebra',23:'Jirafa'}


class Detector:
    def __init__(self, threshold=.38):
        self.minimum = threshold
        model = Path(__file__).parent/'modelos/nanodet.onnx'
        self.net = cv2.dnn.readNetFromONNX(np.frombuffer(model.read_bytes(), dtype=np.uint8))

    def detect(self, image):
        height, width = image.shape[:2]
        scale = 416/max(height,width)
        w,h = max(1,round(width*scale)),max(1,round(height*scale))
        x,y = (416-w)//2,(416-h)//2
        canvas = np.zeros((416,416,3),np.float32)
        canvas[y:y+h,x:x+w] = cv2.resize(image,(w,h),interpolation=cv2.INTER_AREA)[:,:,::-1]
        canvas -= (103.53,116.28,123.675)
        canvas /= (57.375,57.12,58.395)
        self.net.setInput(cv2.dnn.blobFromImage(canvas))
        out = self.net.forward(self.net.getUnconnectedOutLayersNames())
        boxes, scores, ids = [],[],[]
        for stride,probs,offset in zip((8,16,32),out[::2],out[1::2]):
            cls = probs[0].argmax(axis=1)
            conf = probs[0].max(axis=1)
            keep = np.flatnonzero((conf>=self.minimum)&np.isin(cls,list(CLASES)))
            if not len(keep):
                continue
            # Convierte las distribuciones de cada borde en distancias al centro.
            raw = offset[0,keep].reshape(-1,4,8)
            exp = np.exp(raw-raw.max(axis=2,keepdims=True))
            distances = (exp/exp.sum(axis=2,keepdims=True)) @ np.arange(8)*stride
            for n,(l,t,r,b) in zip(keep,distances):
                cy,cx = divmod(int(n),416//stride)
                cx,cy = (cx+.5)*stride-.5-x,(cy+.5)*stride-.5-y
                x1,y1=max(0,int((cx-l)/scale)),max(0,int((cy-t)/scale))
                x2,y2=min(width,int((cx+r)/scale)),min(height,int((cy+b)/scale))
                if x2>x1 and y2>y1:
                    boxes.append([x1,y1,x2-x1,y2-y1])
                    scores.append(float(conf[n]))
                    ids.append(0 if cls[n]==0 else 1)
        if not boxes:
            return []
        selected = cv2.dnn.NMSBoxesBatched(boxes,scores,ids,self.minimum,.5)
        return [(('Persona' if ids[i]==0 else 'Animal'), scores[i], boxes[i]) for i in selected]


def en_zona(box, zone):
    x,y,w,h = box
    a,b,c,d = zone
    return a <= x+w/2 <= a+c and b <= y+h-1 <= b+d


class Alerta:
    """Confirma presencia por clase y evita avisos repetidos mientras siga presente."""
    def __init__(self):
        self.seen = {}
        self.active = set()

    def update(self, labels):
        entered = []
        for label in set(labels) | set(self.seen):
            if label in labels:
                self.seen[label] = max(0,self.seen.get(label,0))+1
                if self.seen[label]>=3 and label not in self.active:
                    entered.append(label)
                    self.active.add(label)
            else:
                self.seen[label] = min(self.seen[label],0)-1
                if self.seen[label]<=-6:
                    self.active.discard(label)
                    del self.seen[label]
        return sorted(entered)
