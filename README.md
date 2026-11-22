# SaaS Django App with a Loan Approval Prediction API

A Django web app deployed on Render. Besides the landing page, authentication and dashboard, it serves a trained Gradient Boosting model through a REST endpoint, `POST /api/predict/`, which a React frontend calls.

- **Live API base:** https://saas-django-app.onrender.com
- **Live frontend:** https://loan-approval-frontend-sof5.onrender.com
- **Frontend repo:** https://github.com/voss-dev/loan-approval-frontend
- **Model training repo:** https://github.com/voss-dev/loan-approval-ml

> Render's free tier sleeps when idle. The first request after a quiet period can take about 50 seconds.

## Features

- Public landing page with a live page-visit counter
- User sign-up and login (django-allauth) and a logged-in dashboard
- Tailwind CSS and Flowbite, downloaded locally with a custom `vendor_pull` command
- **Prediction API:** validated JSON in, approval prediction and probability out
- CORS configured for the React frontend (django-cors-headers)
- Dockerised, served by Gunicorn with WhiteNoise for static files, PostgreSQL on Neon

## Prediction API

### `POST /api/predict/`

Request body (all 13 fields are required):

```json
{
  "person_age": 22,
  "person_gender": "female",
  "person_education": "Master",
  "person_income": 71948,
  "person_emp_exp": 0,
  "person_home_ownership": "RENT",
  "loan_amnt": 35000,
  "loan_intent": "PERSONAL",
  "loan_int_rate": 16.02,
  "loan_percent_income": 0.49,
  "cb_person_cred_hist_length": 3,
  "credit_score": 561,
  "previous_loan_defaults_on_file": "No"
}
```

Allowed values for the text fields:

| Field | Values |
|---|---|
| `person_gender` | `female`, `male` |
| `person_education` | `Associate`, `Bachelor`, `Doctorate`, `High School`, `Master` |
| `person_home_ownership` | `MORTGAGE`, `OTHER`, `OWN`, `RENT` |
| `loan_intent` | `DEBTCONSOLIDATION`, `EDUCATION`, `HOMEIMPROVEMENT`, `MEDICAL`, `PERSONAL`, `VENTURE` |
| `previous_loan_defaults_on_file` | `No`, `Yes` |

Success response (`200 OK`):

```json
{ "prediction": 1, "approved": true, "probability": 0.9955 }
```

`prediction` is `1` for approved and `0` for rejected. `probability` is the model's estimated probability of approval.

Invalid input returns `400 Bad Request` and the model is never called:

```json
{ "errors": { "person_age": ["Ensure this value is greater than or equal to 18."] } }
```

Try it:

```bash
curl -X POST https://saas-django-app.onrender.com/api/predict/ \
  -H "Content-Type: application/json" \
  -d '{"person_age": 5}'
```

### How a request flows

```
JSON -> LoanApplicationSerializer (validation) -> predict_loan() -> JSON
                                                      |
                     DataFrame -> get_dummies -> reindex to the 22 training columns
                                                      |
                     GradientBoostingClassifier.predict / predict_proba
```

Code lives in `src/predictions/`:

- `serializers.py` declares each field and its allowed range or choices
- `services.py` loads the model once at startup and runs the encoding and prediction
- `views.py` and `urls.py` expose the endpoint
- `ml/` holds `loan_model.joblib` and `model_columns.joblib`

The saved column list keeps the live encoding identical to training. The `reindex` step puts the columns in training order and fills missing dummy columns with 0, so a wrong column order cannot silently produce wrong predictions.

## The model

Trained in the [loan-approval-ml](https://github.com/voss-dev/loan-approval-ml) repo on a 45,000-row loan dataset (13 features, binary target `loan_status`, no missing values). Text features were one-hot encoded with `drop_first=True`, giving 22 input columns. Four models were tuned with 5-fold cross-validation on F1 and compared on a stratified 80/20 test split:

| Model | Accuracy | F1 |
|---|---|---|
| Decision Tree (depth 10, entropy) | 91.94% | 0.805 |
| AdaBoost (depth-4 trees, 50 estimators) | 92.26% | 0.817 |
| Random Forest (50 trees) | 92.88% | 0.828 |
| **Gradient Boosting (depth 6, learning rate 0.2, 100 estimators)** | **93.49%** | **0.847** |

Gradient Boosting was chosen because it had the best accuracy and F1. The pinned scikit-learn version (1.9.1) matches the one used for training, because a model saved by one version can misbehave under another.

## Run it locally

You need Python 3.14.

```bash
git clone https://github.com/voss-dev/saas-django-app.git
cd saas-django-app
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd src
python manage.py runserver
```

The project connects to a Neon PostgreSQL database, so set your database settings before starting the server. The prediction endpoint itself does not use the database.

Allowed frontend origins are listed in `CORS_ALLOWED_ORIGINS` in `src/CFEhome/settings.py`. Origins must not end with a slash.

## Deployment

Deployed on Render as a Docker web service. The Dockerfile installs `requirements.txt`, runs `vendor_pull` and `collectstatic`, and starts Gunicorn.

## Limitations and next steps

- The model is a demo trained on a public sample dataset. It is not financial advice and must not be used for real lending decisions.
- The model uses `person_gender` as an input because it is in the dataset. A real lending system should not do this, and a production version would remove it and audit the model for bias.
- The endpoint is public and has no rate limiting yet.
- Automated tests for the endpoint are planned.