import cv2
import mediapipe as mp
import numpy as np


mp_face_mesh = mp.solutions.face_mesh


def get_face_landmarks(image_path):
    image = cv2.imread(image_path)
    if image is None:
        return None

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    with mp_face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True
    ) as face_mesh:

        results = face_mesh.process(image_rgb)

        if not results.multi_face_landmarks:
            return None

        landmarks = results.multi_face_landmarks[0]
        h, w, _ = image.shape

        points = []
        for lm in landmarks.landmark:
            points.append((int(lm.x * w), int(lm.y * h)))

        return points




