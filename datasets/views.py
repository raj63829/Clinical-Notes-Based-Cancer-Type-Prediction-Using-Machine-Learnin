from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Dataset
import pandas as pd

def is_admin(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_admin)
def upload_dataset(request):
    if request.method == 'POST':
        file = request.FILES.get('file')
        
        if not file:
            messages.error(request, 'Please select a file!')
            return redirect('upload_dataset')
        
        if not file.name.endswith('.csv'):
            messages.error(request, 'Please upload a CSV file!')
            return redirect('upload_dataset')
        
        try:
            # Read CSV to validate and count rows
            df = pd.read_csv(file)
            
            # Create dataset record
            dataset = Dataset.objects.create(
                name=file.name,
                file=file,
                uploaded_by=request.user,
                rows_count=len(df)
            )
            
            messages.success(request, f'Dataset "{dataset.name}" uploaded successfully with {len(df)} rows!')
            return redirect('datasets_list')
        
        except Exception as e:
            messages.error(request, f'Error uploading file: {str(e)}')
            return redirect('upload_dataset')
    
    datasets = Dataset.objects.all()
    return render(request, 'datasets/upload.html', {'datasets': datasets})

@login_required
def datasets_list(request):
    datasets = Dataset.objects.all()
    return render(request, 'datasets/list.html', {'datasets': datasets})

@login_required
@user_passes_test(is_admin)
def delete_dataset(request, pk):
    try:
        dataset = Dataset.objects.get(pk=pk)
        dataset.file.delete()
        dataset.delete()
        messages.success(request, 'Dataset deleted successfully!')
    except Dataset.DoesNotExist:
        messages.error(request, 'Dataset not found!')
    
    return redirect('datasets_list')
