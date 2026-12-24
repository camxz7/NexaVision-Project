"""MediaPipe Tasks local. Los tres detectores funcionan de manera independiente."""
from contextlib import ExitStack
from manos import format_hands
from calidad import valid_hand, valid_gesture
import cv2
import mediapipe as mp
import numpy as np

vision = mp.tasks.vision


def points(landmarks, pose=False):
    return [[round(p.x, 5), round(p.y, 5), p.visibility if pose and p.visibility is not None else 1]
            for p in landmarks]


class Engine:
    def __init__(self, folder):
        self.stack = ExitStack()
        self.lite = not (folder / 'face_landmarker.task').is_file() and not (folder / 'pose_landmarker_lite.task').is_file()
        self.secondary = None
        self.secondary_status = 'modelo no instalado'
        candidate = folder / 'movenet_lightning_int8.tflite'
        if candidate.is_file():
            try:
                from movenet import MoveNet
                self.secondary = MoveNet(candidate)
            except Exception as exc:
                self.secondary_status = 'motor secundario no disponible: ' + type(exc).__name__

        def options(name):
            return mp.tasks.BaseOptions(model_asset_buffer=(folder / (name+'.task')).read_bytes())

        self.hands = self.stack.enter_context(vision.GestureRecognizer.create_from_options(
            vision.GestureRecognizerOptions(base_options=options('gesture_recognizer'), num_hands=1 if self.lite else 2)))
        self.body = None if self.lite else self.stack.enter_context(vision.PoseLandmarker.create_from_options(
            vision.PoseLandmarkerOptions(base_options=options('pose_landmarker_lite'))))
        self.face = None if self.lite else self.stack.enter_context(vision.FaceLandmarker.create_from_options(
            vision.FaceLandmarkerOptions(base_options=options('face_landmarker'))))

    def analyze(self, data):
        bgr = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if bgr is None or max(bgr.shape[:2]) > 1200:
            raise ValueError('Imagen inválida')
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        pose = self.body.detect(image).pose_landmarks if self.body else []
        face = self.face.detect(image).face_landmarks if self.face else []
        hands = self.hands.recognize(image)
        formatted = format_hands(hands.hand_landmarks, hands.gestures, points)
        formatted = [h for h in formatted if valid_hand(h['p'])]
        for h in formatted:
            h['name'] = valid_gesture(h['p'], h['name'], h['score'])
        body = points(pose[0], pose=True) if pose else []
        check = {'status': self.secondary_status}
        if self.secondary is not None:
            try:
                from movenet import compare
                check = compare(body, self.secondary.predict(image.numpy_view()))
                for i in check['disagreements']:
                    body[i][2] = 0
            except Exception:
                check = {'status': 'error de inferencia secundaria'}
        return dict(body=body, secondary=check,
                    face=points(face[0]) if face else [],
                    hands=formatted)

    def close(self):
        self.stack.close()
