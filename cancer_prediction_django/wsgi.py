"""
WSGI config for cancer_prediction_django project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cancer_prediction_django.settings')

application = get_wsgi_application()
