import cv2
import os
import numpy as np

dataset_path = "dataset"

recognizer = cv2.face.LBPHFaceRecognizer_create()

faces = []
labels = []

label_map = {}
current_id = 0

for root, dirs, files in os.walk(dataset_path):

    for file in files:
        if file.endswith("jpg") or file.endswith("png"):

            path = os.path.join(root, file)

            name = os.path.basename(root)

            if name not in label_map:
                label_map[name] = current_id
                current_id += 1

            label_id = label_map[name]

            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            img = cv2.resize(img, (200, 200))

            faces.append(img)
            labels.append(label_id)

recognizer.train(faces, np.array(labels))

recognizer.save("trainer.yml")

import pickle
with open("labels.pkl", "wb") as f:
    pickle.dump(label_map, f)

print("Training complete")