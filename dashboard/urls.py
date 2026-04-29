from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('train/', views.train_model_view, name='train_model'),
    path('metrics/<int:training_id>/', views.model_metrics, name='model_metrics'),
    path('comparison/', views.model_comparison, name='model_comparison'),
    path('history/', views.training_history, name='training_history'),
    path('metrics-json/<int:training_id>/', views.metrics_json, name='metrics_json'),
    path('predict/', views.predict_cancer_view, name='predict_cancer'),
    path('predictions/', views.prediction_history, name='prediction_history'),
    path('prediction/<int:prediction_id>/', views.prediction_detail, name='prediction_detail'),
]
