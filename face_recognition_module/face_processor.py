import face_recognition
import cv2
import numpy as np
import os
from PIL import Image
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FaceProcessor:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_roll_numbers = []
        self.tolerance = 0.6  # Face recognition tolerance

    def encode_face_from_image(self, image_path):
        """Extract face encoding from a single face image"""
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)

            # Find faces in the image
            face_locations = face_recognition.face_locations(image)

            if len(face_locations) == 0:
                logger.warning(f"No face found in {image_path}")
                return None
            elif len(face_locations) > 1:
                logger.warning(f"Multiple faces found in {image_path}, using the first one")

            # Get face encoding
            face_encodings = face_recognition.face_encodings(image, face_locations)

            if face_encodings:
                return face_encodings[0]
            else:
                logger.error(f"Could not encode face in {image_path}")
                return None

        except Exception as e:
            logger.error(f"Error processing image {image_path}: {str(e)}")
            return None

    def load_known_faces(self, students_data):
        """Load known face encodings from database"""
        self.known_face_encodings = []
        self.known_face_roll_numbers = []

        for student in students_data:
            if student['face_encoding'] is not None:
                self.known_face_encodings.append(student['face_encoding'])
                self.known_face_roll_numbers.append(student['roll_number'])

        logger.info(f"Loaded {len(self.known_face_encodings)} known faces")

    def process_group_image(self, image_path):
        """Process group image and identify present students"""
        try:
            # Load group image
            image = face_recognition.load_image_file(image_path)

            # Find all faces in the group image
            face_locations = face_recognition.face_locations(image)
            face_encodings = face_recognition.face_encodings(image, face_locations)

            logger.info(f"Found {len(face_locations)} faces in group image")

            present_students = []

            # Compare each face with known faces
            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(
                    self.known_face_encodings,
                    face_encoding,
                    tolerance=self.tolerance
                )

                if True in matches:
                    # Find the best match
                    face_distances = face_recognition.face_distance(
                        self.known_face_encodings,
                        face_encoding
                    )
                    best_match_index = np.argmin(face_distances)

                    if matches[best_match_index]:
                        roll_number = self.known_face_roll_numbers[best_match_index]
                        present_students.append(roll_number)
                        logger.info(f"Recognized student: {roll_number}")
                else:
                    logger.info("Unknown face detected")

            # Remove duplicates (in case same person appears multiple times)
            present_students = list(set(present_students))

            return present_students

        except Exception as e:
            logger.error(f"Error processing group image {image_path}: {str(e)}")
            return []

    def validate_image(self, image_path):
        """Validate if image contains detectable faces"""
        try:
            image = face_recognition.load_image_file(image_path)
            face_locations = face_recognition.face_locations(image)
            return len(face_locations) > 0
        except Exception as e:
            logger.error(f"Error validating image {image_path}: {str(e)}")
            return False

    def save_face_image(self, image_path, roll_number, output_dir):
        """Extract and save individual face images for registration"""
        try:
            image = face_recognition.load_image_file(image_path)
            face_locations = face_recognition.face_locations(image)

            if len(face_locations) == 0:
                return False

            # Save the first face found
            top, right, bottom, left = face_locations[0]

            # Add some margin
            margin = 20
            top = max(0, top - margin)
            right = min(image.shape[1], right + margin)
            bottom = min(image.shape[0], bottom + margin)
            left = max(0, left - margin)

            face_image = image[top:bottom, left:right]
            pil_image = Image.fromarray(face_image)

            output_path = os.path.join(output_dir, f"{roll_number}.jpg")
            pil_image.save(output_path)

            return output_path

        except Exception as e:
            logger.error(f"Error saving face image for {roll_number}: {str(e)}")
            return False
