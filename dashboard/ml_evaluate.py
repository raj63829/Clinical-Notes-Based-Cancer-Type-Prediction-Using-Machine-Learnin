from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
import numpy as np

def evaluate_model(model, X_test, y_test, label_encoder):
    """
    Evaluate model performance and return metrics.
    """
    try:
        # Make predictions
        y_pred = model.predict(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        
        # Classification report
        class_names = list(label_encoder.classes_)
        report = classification_report(y_test, y_pred, target_names=class_names, zero_division=0)
        
        return {
            'accuracy': round(accuracy, 4),
            'precision': round(precision, 4),
            'recall': round(recall, 4),
            'f1_score': round(f1, 4),
            'confusion_matrix': cm.tolist(),
            'class_names': class_names,
            'report': report,
            'y_pred': y_pred.tolist()
        }
    
    except Exception as e:
        return {'error': str(e)}

def get_class_distribution(y_true, label_encoder):
    """
    Get class distribution for pie chart.
    """
    unique, counts = np.unique(y_true, return_counts=True)
    class_names = [label_encoder.classes_[i] for i in unique]
    
    return {
        'classes': class_names,
        'counts': counts.tolist()
    }
