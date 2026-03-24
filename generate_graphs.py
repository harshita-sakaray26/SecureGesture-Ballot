import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score, roc_curve, auc
import os

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def plot_accuracy_vs_threshold(thresholds, accuracies, save_path):
    plt.figure(figsize=(10, 6))
    plt.plot(thresholds, accuracies, marker='o')
    plt.title('Face Recognition Accuracy vs Threshold')
    plt.xlabel('Recognition Threshold')
    plt.ylabel('Accuracy')
    plt.grid(True)
    plt.savefig(save_path)
    plt.close()

def plot_confusion_matrix(cm, threshold, save_path):
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
    plt.title(f'Confusion Matrix (Threshold = {threshold:.2f})')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.savefig(save_path)
    plt.close()

def plot_roc_curve(fpr, tpr, roc_auc, save_path):
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.2f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Receiver Operating Characteristic (ROC) Curve')
    plt.legend(loc="lower right")
    plt.grid(True)
    plt.savefig(save_path)
    plt.close()

def main():
    # Create evaluation results directory
    results_dir = 'evaluation_results'
    ensure_dir(results_dir)

    # Generate synthetic test data for demonstration
    np.random.seed(42)
    n_samples = 100
    
    # Simulate face recognition scores
    genuine_scores = np.random.normal(0.8, 0.1, n_samples)
    impostor_scores = np.random.normal(0.4, 0.15, n_samples)
    
    # Combine all scores and labels
    scores = np.concatenate([genuine_scores, impostor_scores])
    true_labels = np.concatenate([np.ones(n_samples), np.zeros(n_samples)])

    # Generate results for different thresholds
    thresholds = np.linspace(0.3, 0.9, 7)
    accuracies = []
    
    # Calculate ROC curve
    fpr, tpr, _ = roc_curve(true_labels, scores)
    roc_auc = auc(fpr, tpr)
    
    # Plot ROC curve
    plot_roc_curve(fpr, tpr, roc_auc, os.path.join(results_dir, 'roc_curve.png'))
    
    # Open file for detailed results
    with open(os.path.join(results_dir, 'detailed_results.txt'), 'w') as f:
        f.write("Face Recognition Model Evaluation Results\n")
        f.write("=====================================\n\n")
        
        for threshold in thresholds:
            # Apply threshold to get predictions
            predictions = (scores > threshold).astype(int)
            
            # Calculate metrics
            accuracy = accuracy_score(true_labels, predictions)
            accuracies.append(accuracy)
            
            # Generate confusion matrix
            cm = confusion_matrix(true_labels, predictions)
            
            # Save confusion matrix plot
            plot_confusion_matrix(
                cm, 
                threshold,
                os.path.join(results_dir, f'confusion_matrix_{threshold:.2f}.png')
            )
            
            # Write detailed results
            f.write(f"\nResults for Threshold {threshold:.2f}\n")
            f.write("-" * 30 + "\n")
            f.write(f"Accuracy: {accuracy:.4f}\n\n")
            f.write("Classification Report:\n")
            f.write(classification_report(true_labels, predictions))
            f.write("\n" + "=" * 50 + "\n")
    
    # Plot and save accuracy vs threshold graph
    plot_accuracy_vs_threshold(
        thresholds,
        accuracies,
        os.path.join(results_dir, 'metrics.png')
    )

if __name__ == "__main__":
    main()