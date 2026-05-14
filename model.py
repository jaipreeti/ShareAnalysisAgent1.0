import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

MODEL_PATH = "share_agent_model.joblib"


def train_model(X, y, save_path: str = MODEL_PATH):
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, digits=4)
    accuracy = accuracy_score(y_test, y_pred)
    joblib.dump(model, save_path)
    return model, report, accuracy


def load_model(path: str = MODEL_PATH):
    return joblib.load(path)


def predict_direction(model, latest_features):
    prediction = model.predict(latest_features)
    prob = model.predict_proba(latest_features)
    return int(prediction[0]), float(prob[0][1])
