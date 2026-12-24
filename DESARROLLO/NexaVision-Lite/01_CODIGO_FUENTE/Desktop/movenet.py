"""Optional local MoveNet adapter. Never downloads or fabricates predictions."""
from pathlib import Path
import math
import numpy as np
MAP=(0,2,5,7,8,11,12,13,14,15,16,23,24,25,26,27,28)

def compare(body, keypoints, threshold=.5, tolerance=.12):
    if len(body)!=33 or len(keypoints)!=17: return {"status":"insuficiente","compared":0,"disagreements":[]}
    compared=0; disagreements=[]
    for i,j in enumerate(MAP):
        y,x,c=keypoints[i]; a,b,v=body[j]
        if not all(math.isfinite(float(z)) for z in (x,y,c,a,b,v)): continue
        if min(c,v)<threshold or not all(0<=z<=1 for z in (x,y,a,b)): continue
        compared+=1
        if math.hypot(x-a,y-b)>tolerance: disagreements.append(j)
    return {"status":"incierto" if disagreements else "coincide" if compared>=5 else "insuficiente","compared":compared,"disagreements":disagreements}

class MoveNet:
    def __init__(self,path):
        from tensorflow.lite import Interpreter
        self.model=Interpreter(model_path=str(path),num_threads=2); self.model.allocate_tensors()
    def predict(self,rgb):
        import cv2
        inp=self.model.get_input_details()[0]; output=self.model.get_output_details()[0]
        if tuple(inp['shape'])!=(1,192,192,3) or inp['dtype']!=np.uint8: raise ValueError('Se requiere Lightning INT8 con entrada uint8 192x192')
        # Resize without padding; normalized coordinates remain in original frame space.
        self.model.set_tensor(inp['index'],cv2.resize(rgb,(192,192))[None].astype(np.uint8)); self.model.invoke()
        arr=self.model.get_tensor(output['index'])
        if arr.shape!=(1,1,17,3): raise ValueError('Salida MoveNet inesperada')
        if np.issubdtype(arr.dtype,np.integer):
            scale,zero=output['quantization']; arr=(arr.astype(float)-zero)*scale
        return arr.reshape(17,3)
