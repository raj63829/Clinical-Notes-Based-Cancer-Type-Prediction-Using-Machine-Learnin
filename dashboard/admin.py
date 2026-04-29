from django.contrib import admin
from .models import ModelTraining, ModelMetrics

@admin.register(ModelTraining)
class ModelTrainingAdmin(admin.ModelAdmin):
    list_display = ['user', 'trained_at', 'accuracy', 'status']
    list_filter = ['status', 'trained_at']
    search_fields = ['user__username']
    readonly_fields = ['trained_at']

@admin.register(ModelMetrics)
class ModelMetricsAdmin(admin.ModelAdmin):
    list_display = ['training', 'id']
    readonly_fields = ['training']
