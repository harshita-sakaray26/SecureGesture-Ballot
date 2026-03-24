# Simplified imports to avoid dependency conflicts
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

scanned =0
amount=1000
user =0

def face_rec():
    """Simplified face recognition function using OpenCV"""
    try:
        print("Starting face recognition...")
        
        # Initialize camera (try DirectShow on Windows to avoid MSMF issues)
        try_backends = []
        if os.name == 'nt':
            try_backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
        else:
            try_backends = [cv2.CAP_ANY]

        cap = None
        for backend in try_backends:
            try:
                cap = cv2.VideoCapture(0, backend)
                # Try to open and read one frame to validate
                if cap is not None and cap.isOpened():
                    ret, _ = cap.read()
                    if ret:
                        break
                    else:
                        # small sleep then try next
                        import time as _t
                        _t.sleep(0.2)
                        ret2, _ = cap.read()
                        if ret2:
                            break
                # if open but can't read, release and continue
                if cap is not None:
                    cap.release()
                    cap = None
            except Exception:
                cap = None
                continue

        if cap is None or not cap.isOpened():
            print("Error: Could not open camera (tried multiple backends)")
            return "Unknown"

        # Load OpenCV face cascade
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        # Load known faces from the ids folder
        id_folder = '20170512-110547/ids'
        known_faces = {}
        if os.path.exists(id_folder):
            for person_name in os.listdir(id_folder):
                person_path = os.path.join(id_folder, person_name)
                if os.path.isdir(person_path):
                    known_faces[person_name] = []
                    for img_file in os.listdir(person_path):
                        if img_file.endswith('.jpg'):
                            img_path = os.path.join(person_path, img_file)
                            img = cv2.imread(img_path)
                            if img is not None:
                                known_faces[person_name].append(img)
        
        if not known_faces:
            print("No registered faces found. Please register faces first.")
            cap.release()
            cv2.destroyAllWindows()
            return "Unknown"
        
        print(f"Found {len(known_faces)} registered persons")
        for name in known_faces.keys():
            print(f"  - {name}: {len(known_faces[name])} images")
        
        count = 0
        max_attempts = 200
        recognized_person = "Unknown"
        
        print("Looking for face... Position yourself clearly and press 'r' to recognize")
        
        while count < max_attempts:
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
                cv2.putText(frame, "Face Detected - Press 'r' to recognize", 
                          (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            if len(faces) == 0:
                cv2.putText(frame, "No face detected - Please look at camera", 
                          (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow("Face Recognition - Press 'r' to recognize, 'q' to quit", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('r'):
                if len(faces) > 0:
                    # Get the first detected face
                    x, y, w, h = faces[0]
                    face_img = frame[y:y+h, x:x+w]
                    
                    # Simple face matching (compare with stored faces)
                    best_match = "Unknown"
                    best_score = float('inf')
                    
                    print("Comparing with registered faces...")
                    for person_name, stored_faces in known_faces.items():
                        for stored_face in stored_faces:
                            # Resize both images to same size for comparison
                            face_resized = cv2.resize(face_img, (100, 100))
                            stored_resized = cv2.resize(stored_face, (100, 100))
                            
                            # Convert to grayscale
                            face_gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
                            stored_gray = cv2.cvtColor(stored_resized, cv2.COLOR_BGR2GRAY)
                            
                            # Calculate difference using multiple methods
                            # Method 1: Absolute difference
                            diff = cv2.absdiff(face_gray, stored_gray)
                            score1 = np.mean(diff)
                            
                            # Method 2: Histogram comparison
                            hist1 = cv2.calcHist([face_gray], [0], None, [256], [0, 256])
                            hist2 = cv2.calcHist([stored_gray], [0], None, [256], [0, 256])
                            score2 = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
                            # Inverse correlation (higher correlation = lower score)
                            score2 = 1 - score2
                            
                            # Combine scores
                            combined_score = score1 * 0.7 + (score2 * 100) * 0.3
                            
                            if combined_score < best_score:
                                best_score = combined_score
                                best_match = person_name
                        
                        print(f"  {person_name}: {best_score:.2f}")
                    
                    # Threshold for recognition (adjust as needed)
                    print(f"\nBest match: {best_match} with score: {best_score:.2f}")
                    # Adjusted threshold (more forgiving). Tune this value if you get false positives/negatives.
                    if combined_score < 250:
                        recognized_person = best_match
                        print(f"Recognized: {recognized_person}")
                        
                        # Show success
                        cv2.putText(frame, f"Recognized: {recognized_person}!", 
                                  (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 3)
                    else:
                        recognized_person = "Unknown"
                        print(f"Recognition failed (score {best_score:.2f} >= threshold)")
                        cv2.putText(frame, "Recognition failed!", 
                                  (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                    
                    cv2.imshow("Face Recognition - Press 'r' to recognize, 'q' to quit", frame)
                    cv2.waitKey(2000)  # Show result for 2 seconds
                    break
                else:
                    print("No face detected to recognize. Please try again.")
            elif key == ord('q'):
                break
            
            count += 1
        
        cap.release()
        cv2.destroyAllWindows()
        
        print(f"Face recognition result: {recognized_person}")
        return recognized_person
        
    except Exception as e:
        print(f"Error in face_rec: {str(e)}")
        import traceback
        traceback.print_exc()
        return "Unknown"
