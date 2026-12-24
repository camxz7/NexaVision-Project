import {test} from 'node:test';
import assert from 'node:assert/strict';
import {processingSize,drawConnections,PerformanceMeter} from '../web/performance.mjs';
test('Resolución 1: perfil ligero',()=>assert.deepEqual(processingSize(1920,1080,null,'economy'),[480,270]));
test('Resolución 2: perfil equilibrado',()=>assert.deepEqual(processingSize(1920,1080,null,'balanced'),[800,450]));
test('Resolución 3: detalle vertical',()=>assert.deepEqual(processingSize(1080,1920,null,'detail'),[576,1024]));
test('Resolución 4: no amplía una fuente pequeña',()=>assert.deepEqual(processingSize(320,240,null,'detail'),[320,240]));
test('Resolución 5: prioridad manos limita tamaño',()=>assert.deepEqual(processingSize(1920,1080,null,'detail',true),[640,360]));
test('Resolución 6: recorte conserva proporción',()=>assert.deepEqual(processingSize(1920,1080,[.25,.25,.5,.5],'economy'),[480,270]));
const coords=[[.1,.2,1],[.2,.3,1],[.3,.4,1],[.4,.5,0]];
const links=[{start:0,end:1},{start:1,end:2},{start:0,end:2},{start:2,end:3}];
function mock(){const calls=[];const ctx={};for(const name of ['beginPath','moveTo','lineTo','stroke','arc','fill'])ctx[name]=(...args)=>calls.push([name,...args]);return {ctx,calls};}
const count=(calls,name)=>calls.filter(c=>c[0]===name).length;
const vis=p=>!!p&&p[2]>.5;
function draw(thin=false,arr=coords){const {ctx,calls}=mock();drawConnections(ctx,arr,links,vis,100,200,'red',thin);return calls;}
test('Dibujo 1: un trazo para todas las líneas',()=>assert.equal(count(draw(),'stroke'),1));
test('Dibujo 2: oculta puntos no visibles',()=>assert.equal(count(draw(),'lineTo'),3));
test('Dibujo 3: no duplica articulaciones',()=>assert.equal(count(draw(),'arc'),2));
test('Dibujo 4: rostro fino sin círculos',()=>assert.equal(count(draw(true),'arc'),0));
test('Dibujo 5: coordenadas conservadas',()=>assert.ok(draw().some(c=>c[0]==='lineTo'&&c[1]===20&&c[2]===60)));
test('Dibujo 6: sin detecciones no dibuja puntos',()=>assert.equal(count(draw(false,[]),'lineTo'),0));
test('Métricas 1: latencia inicial',()=>assert.deepEqual(new PerformanceMeter().sample(0,35),{fps:'—',ms:35}));
test('Métricas 2: limita publicaciones',()=>{let m=new PerformanceMeter();m.sample(0,20);assert.equal(m.sample(100,120),null)});
test('Métricas 3: estima FPS y trabajo promedio',()=>{let m=new PerformanceMeter();m.sample(0,20);for(let i=100;i<600;i+=100)m.sample(i,i+20);assert.deepEqual(m.sample(1100,1120),{fps:'1.6',ms:20})});
test('Métricas 4: reset elimina datos previos',()=>{let m=new PerformanceMeter();m.sample(0,70);m.reset();assert.deepEqual(m.sample(5000,5010),{fps:'—',ms:10})});
test('Métricas 5: descarta tiempos inválidos',()=>assert.equal(new PerformanceMeter().sample(10,2),null));
