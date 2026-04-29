from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from datasets.models import Dataset
from .models import ModelTraining, ModelMetrics, Prediction
from .ml_train import train_model, load_models
from .ml_evaluate import evaluate_model, get_class_distribution
import json
import os
from pathlib import Path

def is_admin(user):
    return user.is_staff or (hasattr(user, 'profile') and user.profile.role == 'admin')

@login_required
def dashboard(request):
    """Main dashboard page with summary metrics."""
    try:
        latest_training = ModelTraining.objects.filter(status='completed').first()
    except:
        latest_training = None
    
    datasets_count = Dataset.objects.count()
    trainings_count = ModelTraining.objects.filter(status='completed').count()
    
    context = {
        'latest_training': latest_training,
        'datasets_count': datasets_count,
        'trainings_count': trainings_count,
    }
    
    return render(request, 'dashboard/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def train_model_view(request):
    """Train model on selected dataset."""
    if request.method == 'POST':
        dataset_id = request.POST.get('dataset_id')
        
        try:
            dataset = Dataset.objects.get(id=dataset_id)
            dataset_path = dataset.file.path
            
            if not os.path.exists(dataset_path):
                messages.error(request, 'Dataset file not found!')
                return redirect('train_model')
            
            # Train model
            result = train_model(dataset_path)
            
            if result['status'] == 'success':
                # Evaluate model
                X_test = result['X_test']
                y_test = result['y_test']
                model = result['model']
                label_encoder = result['label_encoder']
                
                metrics = evaluate_model(model, X_test, y_test, label_encoder)
                
                if 'error' not in metrics:
                    # Save training record
                    training = ModelTraining.objects.create(
                        user=request.user,
                        dataset_path=dataset_path,
                        accuracy=metrics['accuracy'],
                        precision=metrics['precision'],
                        recall=metrics['recall'],
                        f1_score=metrics['f1_score'],
                        confusion_matrix=json.dumps(metrics['confusion_matrix']),
                        status='completed'
                    )
                    
                    ModelMetrics.objects.create(
                        training=training,
                        class_names=json.dumps(metrics['class_names']),
                        predictions=json.dumps(metrics['y_pred'])
                    )
                    
                    messages.success(request, f'Model trained successfully! Accuracy: {metrics["accuracy"]}')
                    return redirect('model_metrics', training_id=training.id)
                else:
                    messages.error(request, f'Evaluation error: {metrics.get("error")}')
            else:
                messages.error(request, f'Training failed: {result.get("message")}')
        
        except Dataset.DoesNotExist:
            messages.error(request, 'Dataset not found!')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        
        return redirect('train_model')
    
    datasets = Dataset.objects.all()
    return render(request, 'dashboard/train.html', {'datasets': datasets})

@login_required
def model_metrics(request, training_id):
    """Display model metrics and evaluation results."""
    try:
        training = ModelTraining.objects.get(id=training_id)
        metrics_data = training.modelmetrics
        
        class_names = metrics_data.get_class_names()
        confusion_matrix = training.get_confusion_matrix()
        
        context = {
            'training': training,
            'metrics': {
                'accuracy': training.accuracy,
                'precision': training.precision,
                'recall': training.recall,
                'f1_score': training.f1_score,
            },
            'class_names': class_names,
            'confusion_matrix': confusion_matrix,
        }
        
        return render(request, 'dashboard/metrics.html', context)
    except:
        messages.error(request, 'Training record not found!')
        return redirect('dashboard')

@login_required
def model_comparison(request):
    """Compare multiple model trainings."""
    trainings = ModelTraining.objects.filter(status='completed').order_by('-trained_at')[:5]
    
    context = {
        'trainings': trainings,
    }
    
    return render(request, 'dashboard/comparison.html', context)

@login_required
def training_history(request):
    """View all training history."""
    trainings = ModelTraining.objects.all().order_by('-trained_at')
    
    context = {
        'trainings': trainings,
    }
    
    return render(request, 'dashboard/history.html', context)

@login_required
@require_http_methods(["GET"])
def metrics_json(request, training_id):
    """Return metrics as JSON for charts."""
    try:
        training = ModelTraining.objects.get(id=training_id)
        metrics_data = training.modelmetrics
        
        return JsonResponse({
            'accuracy': training.accuracy,
            'precision': training.precision,
            'recall': training.recall,
            'f1_score': training.f1_score,
            'class_names': metrics_data.get_class_names(),
            'confusion_matrix': training.get_confusion_matrix(),
        })
    except:
        return JsonResponse({'error': 'Training not found'}, status=404)

import numpy as np
from django.conf import settings
from .ml_train import load_models
from .ml_preprocess import clean_text


@login_required
def predict_cancer_view(request):
    prediction_result = None

    if request.method == "POST":
        clinical_note = request.POST.get("clinical_note", "").strip()

        if not clinical_note:
            messages.error(request, "Please enter a clinical note.")
            return redirect("predict_cancer")

        models = load_models()

        # 🔥 THIS IS THE SAME FUNCTION THAT WORKS IN SHELL
        if models is None:
            messages.error(request, "Models not trained yet. Please train a model first.")
            return redirect("train_model")

        model = models["model"]
        tfidf = models["tfidf"]
        le = models["label_encoder"]

        cleaned_text = clean_text(clinical_note)
        X = tfidf.transform([cleaned_text])

        probs = model.predict_proba(X)[0]
        idx = int(np.argmax(probs))

        prediction = le.inverse_transform([idx])[0]
        confidence = float(probs[idx] * 100)

        all_predictions = {
            le.inverse_transform([i])[0]: float(prob * 100)
            for i, prob in enumerate(probs)
        }

        pred_obj = Prediction.objects.create(
            user=request.user,
            training=ModelTraining.objects.filter(status="completed").first(),
            clinical_note=clinical_note,
            predicted_cancer_type=prediction,
            confidence_score=confidence,
            all_predictions=json.dumps(all_predictions),
        )

        prediction_result = {
            "prediction": prediction,
            "confidence": confidence,
            "all_predictions": all_predictions,
        }

        messages.success(
            request,
            f"Prediction: {prediction} ({confidence:.1f}% confidence)"
        )

    user_predictions = Prediction.objects.filter(user=request.user)[:10]

    return render(
        request,
        "dashboard/predict.html",
        {
            "prediction_result": prediction_result,
            "user_predictions": user_predictions,
        },
    )

@login_required
def prediction_history(request):
    """View all user's predictions."""
    predictions = Prediction.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'predictions': predictions,
    }
    
    return render(request, 'dashboard/prediction_history.html', context)

@login_required
def prediction_detail(request, prediction_id):
    """View details of a single prediction."""
    try:
        prediction = Prediction.objects.get(id=prediction_id, user=request.user)
        all_predictions = prediction.get_all_predictions()
        
        context = {
            'prediction': prediction,
            'all_predictions': all_predictions,
        }
        
        return render(request, 'dashboard/prediction_detail.html', context)
    except Prediction.DoesNotExist:
        messages.error(request, 'Prediction not found.')
        return redirect('prediction_history')
