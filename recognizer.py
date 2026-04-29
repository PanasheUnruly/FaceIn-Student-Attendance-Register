import face_recognition
import os

class Recognizer:
    def __init__(self):
        self.known_encodings = []
        self.names = []
        self.load_faces()

    def load_faces(self):
        for file in os.listdir("students"):
            img = face_recognition.load_image_file(f"students/{file}")
            enc = face_recognition.face_encodings(img)[0]

            self.known_encodings.append(enc)
            self.names.append(file.split(".")[0])

    def identify(self, frame):
        rgb = frame[:, :, ::-1]
        locations = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, locations)

        results = []

        for face in encodings:
            matches = face_recognition.compare_faces(self.known_encodings, face)

            name = "Unknown"

            if True in matches:
                idx = matches.index(True)
                name = self.names[idx]

            results.append(name)

        return results, locations