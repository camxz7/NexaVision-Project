import numpy as np
import pytest
from movenet import compare, MAP
@pytest.mark.parametrize('index',range(17))
def test_disagreement(index):
    body=[[.5,.5,1] for _ in range(33)]; k=np.full((17,3),.5); k[:,2]=1; k[index,0]=.9
    assert compare(body,k)['disagreements']==[MAP[index]]
@pytest.mark.parametrize('index',range(17))
def test_low_confidence(index):
    body=[[.5,.5,1] for _ in range(33)]; k=np.full((17,3),.5); k[:,2]=1; k[index]=[.9,.9,.1]
    assert compare(body,k)['status']=='coincide'
@pytest.mark.parametrize('count',[0,1,2,3,4])
def test_insufficient(count):
    body=[[.5,.5,1] for _ in range(33)]; k=np.zeros((17,3)); k[:count]=[.5,.5,1]
    assert compare(body,k)['status']=='insuficiente'
