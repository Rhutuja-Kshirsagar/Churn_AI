# ChurnScope 
Built an end-to-end churn prediction pipeline on a 7,000+ record telecom customer dataset (Maven Analytics via Kaggle) to identify at-risk customers and flag key churn drivers.
#live demo

https://churn-ai-1.onrender.com/

Cleaned and engineered features across billing, service usage, and demographic data, handling missing values across 15+ columns and removing leakage-prone fields (total revenue, churn reason/category)
Built a preprocessing pipeline (StandardScaler + OneHotEncoder via ColumnTransformer) and benchmarked Logistic Regression, Decision Tree, and Random Forest classifiers
Tuned tree depth using train/validation curves to control overfitting; best model achieved ~83% test accuracy and 0.885 ROC-AUC
Serialized trained models with Pickle for reuse/deployment
Tools: Python, scikit-learn, Pandas, NumPy, Matplotlib/Seaborn

## What's in here
```
churnscope_render_deploy/
├── app.py             # Flask app (reads PORT from env, gunicorn-ready)
├── model/              # pickled sklearn pipeline
├── templates/           # dashboard HTML
├── static/              # CSS + JS
├── requirements.txt      # pinned deps incl. gunicorn
├── Procfile              # tells Render how to start the app
├── render.yaml            # optional one-click Blueprint config
├── runtime.txt             # pins Python version
└── .gitignore
```


