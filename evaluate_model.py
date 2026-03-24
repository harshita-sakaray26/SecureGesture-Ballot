import os
import cv2
import numpy as np
from sklearn.metrics import confusion_matrix, classification_report
import matplotlib.pyplot as plt
import seaborn as sns

def load_face_data(base_path='20170512-110547/ids'):
    """Load all face images and labels from the ids directory"""
    face_data = []
    labels = []
    label_names = {}
    
    # Get all person directories
    person_dirs = [d for d in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, d))]
    
    for idx, person in enumerate(person_dirs):
        person_path = os.path.join(base_path, person)
        label_names[idx] = person
        
        # Load each image for this person
        for img_file in os.listdir(person_path):
            if img_file.endswith('.jpg'):
                img_path = os.path.join(person_path, img_file)
                img = cv2.imread(img_path)
                if img is not None:
                    # Convert to grayscale and resize for consistency
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    resized = cv2.resize(gray, (100, 100))
                    face_data.append(resized)
                    labels.append(idx)
    
    return np.array(face_data), np.array(labels), label_names

def compute_face_similarity(img1, img2):
    """Compute similarity score between two face images"""
    # Method 1: Absolute difference
    diff = cv2.absdiff(img1, img2)
    score1 = np.mean(diff)
    
    # Method 2: Histogram comparison
    hist1 = cv2.calcHist([img1], [0], None, [256], [0, 256])
    hist2 = cv2.calcHist([img2], [0], None, [256], [0, 256])
    score2 = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
    score2 = 1 - score2  # Convert correlation to distance
    
    # Combine scores (weighted average)
    return score1 * 0.7 + (score2 * 100) * 0.3

def evaluate_recognition(face_data, labels, label_names, thresholds=[50, 100, 150, 200, 250]):
    """Evaluate recognition performance across different thresholds"""
    results = {}
    n_samples = len(face_data)
    
    print(f"Evaluating {n_samples} face images across {len(label_names)} people")
    print("Testing thresholds:", thresholds)
    
    for threshold in thresholds:
        y_true = []
        y_pred = []
        
        # Test each image against all others
        for i in range(n_samples):
            test_img = face_data[i]
            true_label = labels[i]
            
            # Find best match (excluding self)
            best_score = float('inf')
            best_match = None
            
            for j in range(n_samples):
                if i != j:  # Don't compare with self
                    score = compute_face_similarity(test_img, face_data[j])
                    if score < best_score:
                        best_score = score
                        best_match = labels[j]
            
            # If score is above threshold, mark as "unknown"
            pred_label = best_match if best_score < threshold else -1
            
            y_true.append(true_label)
            y_pred.append(pred_label)
        
        # Calculate metrics
        cm = confusion_matrix(y_true, y_pred, labels=list(range(-1, len(label_names))))
        report = classification_report(y_true, y_pred, labels=list(range(len(label_names))), 
                                    target_names=list(label_names.values()))
        
        # Calculate accuracy and error rates
        correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
        accuracy = correct / n_samples
        false_positive = sum(1 for t, p in zip(y_true, y_pred) if t != p and p != -1)
        false_negative = sum(1 for t, p in zip(y_true, y_pred) if t != p and p == -1)
        
        results[threshold] = {
            'accuracy': accuracy,
            'false_positive_rate': false_positive / n_samples,
            'false_negative_rate': false_negative / n_samples,
            'confusion_matrix': cm,
            'classification_report': report
        }
        
        print(f"\nResults for threshold {threshold}:")
        print(f"Accuracy: {accuracy:.2%}")
        print(f"False Positive Rate: {false_positive / n_samples:.2%}")
        print(f"False Negative Rate: {false_negative / n_samples:.2%}")
        print("\nClassification Report:")
        print(report)
    
    return results

def plot_confusion_matrix(cm, labels, title):
    """Plot a confusion matrix heatmap"""
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Unknown'] + list(labels.values()),
                yticklabels=list(labels.values()))
    plt.title(title)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.tight_layout()
    return plt.gcf()

def plot_metrics(results):
    """Plot accuracy and error rates across thresholds"""
    thresholds = list(results.keys())
    metrics = {
        'Accuracy': [r['accuracy'] for r in results.values()],
        'False Positive Rate': [r['false_positive_rate'] for r in results.values()],
        'False Negative Rate': [r['false_negative_rate'] for r in results.values()]
    }
    
    plt.figure(figsize=(10, 6))
    for metric, values in metrics.items():
        plt.plot(thresholds, values, marker='o', label=metric)
    
    plt.xlabel('Threshold')
    plt.ylabel('Rate')
    plt.title('Recognition Metrics vs Threshold')
    plt.legend()
    plt.grid(True)
    return plt.gcf()

def main():
    # Load all face data
    print("Loading face data...")
    face_data, labels, label_names = load_face_data()
    
    if len(face_data) == 0:
        print("No face data found! Please register some users first.")
        return
    
    print(f"\nLoaded {len(face_data)} images for {len(label_names)} people:")
    for idx, name in label_names.items():
        count = sum(1 for label in labels if label == idx)
        print(f"  - {name}: {count} images")
    
    # Run evaluation
    results = evaluate_recognition(face_data, labels, label_names)
    
    # Save results
    os.makedirs('evaluation_results', exist_ok=True)
    
    # Plot and save confusion matrix for each threshold
    for threshold, result in results.items():
        cm_fig = plot_confusion_matrix(
            result['confusion_matrix'], 
            label_names,
            f'Confusion Matrix (Threshold={threshold})'
        )
        cm_fig.savefig(f'evaluation_results/confusion_matrix_{threshold}.png')
        plt.close(cm_fig)
    
    # Plot and save metrics
    metrics_fig = plot_metrics(results)
    metrics_fig.savefig('evaluation_results/metrics.png')
    plt.close(metrics_fig)
    
    # Save detailed results to text file
    with open('evaluation_results/detailed_results.txt', 'w') as f:
        for threshold, result in results.items():
            f.write(f"\n{'='*50}\n")
            f.write(f"Results for threshold {threshold}:\n")
            f.write(f"Accuracy: {result['accuracy']:.2%}\n")
            f.write(f"False Positive Rate: {result['false_positive_rate']:.2%}\n")
            f.write(f"False Negative Rate: {result['false_negative_rate']:.2%}\n")
            f.write("\nClassification Report:\n")
            f.write(result['classification_report'])
            f.write("\n")
    
    print("\nEvaluation complete! Results saved to 'evaluation_results' directory.")
    print("Review the following files:")
    print("- detailed_results.txt - Full metrics and classification reports")
    print("- metrics.png - Graph showing accuracy vs threshold")
    print("- confusion_matrix_*.png - Confusion matrices for each threshold")

if __name__ == '__main__':
    main()