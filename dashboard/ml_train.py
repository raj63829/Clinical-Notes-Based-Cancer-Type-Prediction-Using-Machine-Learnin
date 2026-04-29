import pandas as pd
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
from .ml_preprocess import clean_text
from django.conf import settings

def train_model(csv_path):
    """
    Train ML model on clinical notes dataset.
    """
    try:
        # Load CSV
        df = pd.read_csv(csv_path)

        if 'text' not in df.columns or 'label' not in df.columns:
            raise ValueError("CSV must contain 'text' and 'label' columns")

        # Clean text
        df['clean_text'] = df['text'].astype(str).apply(clean_text)

        # Drop empty rows
        df = df[df['clean_text'].str.strip().str.len() > 0]

        if df.empty:
            raise ValueError("No valid text after preprocessing")

        # TF-IDF
        tfidf = TfidfVectorizer(
            max_features=500,
            min_df=2,
            max_df=0.8
        )
        X = tfidf.fit_transform(df['clean_text'])

        # Encode labels
        le = LabelEncoder()
        y = le.fit_transform(df['label'])

        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42,
            stratify=y
        )

        # Train model
        model = XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            objective='multi:softprob',
            eval_metric='mlogloss',
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_train, y_train)

        # Save models
        os.makedirs(settings.MODELS_DIR, exist_ok=True)

        model_path = settings.MODELS_DIR / "model.pkl"
        tfidf_path = settings.MODELS_DIR / "tfidf.pkl"
        le_path = settings.MODELS_DIR / "label_encoder.pkl"

        pickle.dump(model, open(model_path, "wb"))
        pickle.dump(tfidf, open(tfidf_path, "wb"))
        pickle.dump(le, open(le_path, "wb"))

        return {
            'status': 'success',
            'train_size': X_train.shape[0],   # ✅ FIXED
            'test_size': X_test.shape[0],     # ✅ FIXED
            'classes': len(le.classes_),
            'class_names': list(le.classes_),
            'X_test': X_test,
            'y_test': y_test,
            'model': model,
            'label_encoder': le
        }

    except Exception as e:
        return {
            'status': 'error',
            'message': str(e)
        }

def load_models():
    try:
        model_path = settings.MODELS_DIR / "model.pkl"
        tfidf_path = settings.MODELS_DIR / "tfidf.pkl"
        le_path = settings.MODELS_DIR / "label_encoder.pkl"

        if not model_path.exists() or not tfidf_path.exists() or not le_path.exists():
            return None

        with open(model_path, "rb") as f:
            model = pickle.load(f)
        with open(tfidf_path, "rb") as f:
            tfidf = pickle.load(f)
        with open(le_path, "rb") as f:
            le = pickle.load(f)

        return {
            "model": model,
            "tfidf": tfidf,
            "label_encoder": le
        }

    except Exception as e:
        print("Load model error:", e)
        return None

