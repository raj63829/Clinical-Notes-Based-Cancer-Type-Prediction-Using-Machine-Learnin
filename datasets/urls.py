from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_dataset, name='upload_dataset'),
    path('list/', views.datasets_list, name='datasets_list'),
    path('delete/<int:pk>/', views.delete_dataset, name='delete_dataset'),
]
