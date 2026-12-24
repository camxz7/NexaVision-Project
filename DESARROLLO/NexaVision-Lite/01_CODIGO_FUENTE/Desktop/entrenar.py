"""Ajuste opcional de piedra, papel y tijera. Requiere scikit-learn y el JSONL de muestras.py."""
import json
from pathlib import Path
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import confusion_matrix

labels=['rock','paper','scissors','none']
names=['Closed_Fist','Open_Palm','Victory','']
rows=[json.loads(row) for row in Path(sys.argv[1]).read_text().splitlines()]
y=np.array([labels.index(r[0]) for r in rows])
X=np.zeros((len(rows),210))
valid=np.zeros(len(rows),bool)
for i,(_,_,hands) in enumerate(rows):
    if not hands:
        continue
    p=np.array(hands[0]['p'])[:,:2]
    if p.shape!=(21,2) or p.min()<0 or p.max()>1:
        continue
    d=np.linalg.norm(p[:,None]-p[None,:],axis=2)
    X[i]=d[np.triu_indices(21,1)]/max(.001,d[0,9]+d[5,17])
    valid[i]=True

def train(idx):
    mask=idx[valid[idx]]
    return LogisticRegression(C=2,max_iter=2000).fit(X[mask],y[mask])

def predict(m,idx):
    p=m.predict_proba(X[idx])
    return np.where(valid[idx]&(p.max(axis=1)>=.65),p.argmax(axis=1),3)

pred=np.full(len(rows),3)
folds=StratifiedKFold(5,shuffle=True,random_state=42)
for n,(it,iv) in enumerate(folds.split(X,y)):
    model=train(it)
    pred[iv]=predict(model,iv)
    print('Grupo',n+1,'aciertos',int((pred[iv]==y[iv]).sum()),'de',len(iv))
    if n==0:
        output={'names':names,'weights':model.coef_.round(8).tolist(),'bias':model.intercept_.round(8).tolist()}
        Path(__file__).with_name('web').joinpath('rps.mjs').write_text('export default '+json.dumps(output)+';\n')
        Path('reserva.json').write_text(json.dumps([rows[i] for i in iv]))
        print('Matriz de la versión distribuida',confusion_matrix(y[iv],pred[iv]),sep='\n')
print('Validación cruzada',confusion_matrix(y,pred),sep='\n')
