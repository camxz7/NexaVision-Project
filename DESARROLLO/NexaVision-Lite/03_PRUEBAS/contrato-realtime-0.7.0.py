from pathlib import Path
import unittest
root=Path(__file__).resolve().parents[1]
web=root/'01_CODIGO_FUENTE/Desktop/web'
js=(web/'app.js').read_text()
html=(web/'index.html').read_text()
class Contract(unittest.TestCase):
 def test_video_inside_stage(self):self.assertLess(html.index('id="stage"'),html.index('id="video"'));self.assertLess(html.index('id="video"'),html.index('id="view"'))
 def test_preview_independent(self):self.assertIn('video.hidden=source!==video',js);self.assertNotIn('ctx.drawImage(work,0,0)',js)
 def test_worker_classic(self):self.assertIn("new Worker(new URL('inference-worker.js'",(web/'worker-client.mjs').read_text());self.assertIn("await import('./inference.mjs')",(web/'inference-worker.js').read_text())
 def test_video_mode(self):s=(web/'inference.mjs').read_text();self.assertIn('recognizeForVideo',s);self.assertIn('detectForVideo',s);self.assertIn("live?'VIDEO':'IMAGE'",s)
 def test_gpu_cpu_fallback(self):self.assertIn("['GPU','CPU']",(web/'inference.mjs').read_text());self.assertIn('jobEngine instanceof WorkerVision',js)
 def test_fps_separated(self):self.assertIn("'Vídeo '+m.video+' FPS · Manos '",js);self.assertIn("metrics.mark('video',now)",js);self.assertIn('metrics.mark(key,now)',js)
 def test_projection_source_not_claimed_binary(self):self.assertIn('last<40',(root/'01_CODIGO_FUENTE/Android/android/Projection.java').read_text())
 def test_trail_optional(self):self.assertIn('id="trail"',html);self.assertIn("if($('trail').checked)",js)
if __name__=='__main__':unittest.main(verbosity=2)
