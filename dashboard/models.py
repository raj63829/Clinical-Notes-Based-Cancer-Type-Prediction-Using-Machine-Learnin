from django.db import models
from django.contrib.auth.models import User
import json

class ModelTraining(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    dataset_path = models.CharField(max_length=500)
    trained_at = models.DateTimeField(auto_now_add=True)
    accuracy = models.FloatField(null=True, blank=True)
    precision = models.FloatField(null=True, blank=True)
    recall = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    confusion_matrix = models.TextField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[('completed', 'Completed'), ('failed', 'Failed')],
        default='completed'
    )
    
    def __str__(self):
        return f"Training by {self.user.username} on {self.trained_at}"
    
    def get_confusion_matrix(self):
        return json.loads(self.confusion_matrix) if self.confusion_matrix else None
    
    class Meta:
        ordering = ['-trained_at']

class ModelMetrics(models.Model):
    training = models.OneToOneField(ModelTraining, on_delete=models.CASCADE)
    class_names = models.TextField()  # JSON string
    predictions = models.TextField()  # JSON string
    
    def get_class_names(self):
        return json.loads(self.class_names)
    
    def get_predictions(self):
        return json.loads(self.predictions)

class Prediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    training = models.ForeignKey(ModelTraining, on_delete=models.CASCADE, related_name='predictions')
    clinical_note = models.TextField()
    predicted_cancer_type = models.CharField(max_length=100)
    confidence_score = models.FloatField()
    all_predictions = models.TextField()  # JSON string with all class probabilities
    created_at = models.DateTimeField(auto_now_add=True)
    
    def get_all_predictions(self):
        return json.loads(self.all_predictions) if self.all_predictions else {}
    
    def __str__(self):
        return f"Prediction by {self.user.username}: {self.predicted_cancer_type} ({self.confidence_score}%)"
    
    class Meta:
        ordering = ['-created_at']
