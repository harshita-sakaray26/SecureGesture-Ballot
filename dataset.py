# Temporarily simplified imports to avoid dependency conflicts
import cv2
import numpy as np
import os
import time
import random
import datetime

# Mock functions for face recognition (temporarily)
def pairwise_distances(embeddings1, embeddings2):
    """Mock pairwise distances function"""
    if len(embeddings1.shape) == 1:
        embeddings1 = embeddings1.reshape(1, -1)
    if len(embeddings2.shape) == 1:
        embeddings2 = embeddings2.reshape(1, -1)
    
    # Simple Euclidean distance calculation
    distances = []
    for emb1 in embeddings1:
        row_distances = []
        for emb2 in embeddings2:
            dist = np.sqrt(np.sum((emb1 - emb2) ** 2))
            row_distances.append(dist)
        distances.append(row_distances)
    
    return np.array(distances)

class IdData:
    """Keeps track of known identities and calculates id matches"""

    def __init__(
        self, id_folder, mtcnn, sess, embeddings, images_placeholder, phase_train_placeholder, distance_treshold
    ):
        print("Loading known identities: ", end="")
        self.distance_treshold = distance_treshold
        self.id_folder = id_folder
        self.mtcnn = mtcnn
        self.id_names = []
        self.embeddings = None

        image_paths = []
        os.makedirs(id_folder, exist_ok=True)
        ids = os.listdir(os.path.expanduser(id_folder))
        if not ids:
            return

        for id_name in ids:
            id_dir = os.path.join(id_folder, id_name)
            image_paths = image_paths + [os.path.join(id_dir, img) for img in os.listdir(id_dir)]

        print("Found %d images in id folder" % len(image_paths))
        aligned_images, id_image_paths = self.detect_id_faces(image_paths)
        feed_dict = {images_placeholder: aligned_images, phase_train_placeholder: False}
        self.embeddings = sess.run(embeddings, feed_dict=feed_dict)

        if len(id_image_paths) < 5:
            self.print_distance_table(id_image_paths)

    def add_id(self, embedding, new_id, face_patch):
        if self.embeddings is None:
            self.embeddings = np.atleast_2d(embedding)
        else:
            self.embeddings = np.vstack([self.embeddings, embedding])
        self.id_names.append(new_id)
        id_folder = os.path.join(self.id_folder, new_id)
        os.makedirs(id_folder, exist_ok=True)
        filenames = [s.split(".")[0] for s in os.listdir(id_folder)]
        numbered_filenames = [int(f) for f in filenames if f.isdigit()]
        img_number = max(numbered_filenames) + 1 if numbered_filenames else 0
        cv2.imwrite(os.path.join(id_folder, f"{img_number}.jpg"), face_patch)
        return True

    def detect_id_faces(self, image_paths):
        aligned_images = []
        id_image_paths = []
        for image_path in image_paths:
            image = cv2.imread(os.path.expanduser(image_path), cv2.IMREAD_COLOR)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            face_patches, _, _ = detect_and_align.detect_faces(image, self.mtcnn)
            if len(face_patches) > 1:
                print(
                    "Warning: Found multiple faces in id image: %s" % image_path
                    + "\nMake sure to only have one face in the id images. "
                    + "If that's the case then it's a false positive detection and"
                    + " you can solve it by increasing the thresolds of the cascade network"
                )
            aligned_images = aligned_images + face_patches
            id_image_paths += [image_path] * len(face_patches)
            path = os.path.dirname(image_path)
            self.id_names += [os.path.basename(path)] * len(face_patches)

        return np.stack(aligned_images), id_image_paths

    def print_distance_table(self, id_image_paths):
        """Prints distances between id embeddings"""
        distance_matrix = pairwise_distances(self.embeddings, self.embeddings)
        image_names = [path.split("/")[-1] for path in id_image_paths]
        print("Distance matrix:\n{:20}".format(""), end="")
        [print("{:20}".format(name), end="") for name in image_names]
        for path, distance_row in zip(image_names, distance_matrix):
            print("\n{:20}".format(path), end="")
            for distance in distance_row:
                print("{:20}".format("%0.3f" % distance), end="")
        print()

    def find_matching_ids(self, embs):
        if self.id_names:
            matching_ids = []
            matching_distances = []
            distance_matrix = pairwise_distances(embs, self.embeddings)
            for distance_row in distance_matrix:
                min_index = np.argmin(distance_row)
                if distance_row[min_index] < self.distance_treshold:
                    matching_ids.append(self.id_names[min_index])
                    matching_distances.append(distance_row[min_index])
                else:
                    matching_ids.append(None)
                    matching_distances.append(None)
        else:
            matching_ids = [None] * len(embs)
            matching_distances = [np.inf] * len(embs)
        return matching_ids, matching_distances

def load_model(model):
    model_exp = os.path.expanduser(model)
    if os.path.isfile(model_exp):
        print("Loading model filename: %s" % model_exp)
        with open(model_exp, "rb") as f:
            graph_def = tf.GraphDef()
            graph_def.ParseFromString(f.read())
            tf.import_graph_def(graph_def, name="")
    else:
        raise ValueError("Specify model file, not directory!")

def create_dataset(Name):
    """Simplified face capture function using OpenCV"""
    try:
        print(f"Starting face registration for: {Name}")
        
        # Create directory for storing face images
        id_folder = '20170512-110547/ids'
        user_folder = os.path.join(id_folder, Name)
        os.makedirs(user_folder, exist_ok=True)
        print(f"User folder created: {user_folder}")
        
        # Initialize camera
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Could not open camera")
            return Name
        
        # Load OpenCV face cascade
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        face_count = 0
        frames_processed = 0
        max_frames = 200  # Limit frames
        
        print("Looking for face... Position yourself clearly and press 'c' to capture")
        print("Make sure your face is clearly visible in the camera")
        print("You can capture multiple times for better recognition")
        
        while frames_processed < max_frames:
            ret, frame = cap.read()
            
            if not ret:
                print("Error: Could not read frame from camera")
                break
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            # Draw rectangles around faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Face Detected - Press 'c' to capture ({face_count}/3)", 
                          (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            if len(faces) == 0:
                cv2.putText(frame, "No face detected - Please look at camera", 
                          (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.putText(frame, f"Captured: {face_count}/3", (10, frame.shape[0] - 20), 
                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow("Face Registration - Press 'c' to capture, 'q' to finish", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('c'):
                if len(faces) > 0:
                    # Capture the first detected face
                    x, y, w, h = faces[0]
                    face_img = frame[y:y+h, x:x+w]
                    
                    # Save the face image
                    img_filename = os.path.join(user_folder, f"{face_count}.jpg")
                    cv2.imwrite(img_filename, face_img)
                    
                    print(f"Face image saved: {img_filename}")
                    face_count += 1
                    
                    # Show success message
                    cv2.putText(frame, f"Face {face_count} captured successfully!", 
                              (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.imshow("Face Registration - Press 'c' to capture, 'q' to finish", frame)
                    cv2.waitKey(500)  # Show success message briefly
                else:
                    print("No face detected to capture. Please try again.")
            
            elif key == ord('q') and face_count > 0:
                break
            
            frames_processed += 1
        
        cap.release()
        cv2.destroyAllWindows()
        
        if face_count > 0:
            print(f"Face registration completed successfully for: {Name} ({face_count} images saved)")
            return Name
        else:
            print(f"Face registration failed for: {Name} - No face captured")
            return Name
            
    except Exception as e:
        print(f"Error in create_dataset: {str(e)}")
        import traceback
        traceback.print_exc()
        return Name
