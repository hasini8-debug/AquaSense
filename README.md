# 💧 AquaSense – AI-Powered Water Quality Prediction System

AquaSense is a machine-learning-based web application that predicts whether a water sample is **Potable or Not Potable** based on its physical and chemical characteristics.

Built using Python, Scikit-learn and Streamlit, the application provides water quality predictions, estimated class probabilities, downloadable PDF reports and prediction history management.

---

## 🌊 Project Overview

Access to safe drinking water is essential for public health. Evaluating water quality involves analyzing several physical and chemical parameters that influence its suitability for consumption.

AquaSense uses a trained Random Forest classification model to analyze nine water quality parameters and predict the potability of a given sample.

The application provides an interactive interface where users can enter water measurements, view prediction results and maintain a record of previous predictions.

## ✨ Features

- **Water Quality Prediction:** Classifies water samples as Potable or Not Potable.
- **Nine Input Parameters:** Accepts physical and chemical water measurements.
- **Prediction Probabilities:** Displays estimated probabilities for both classes.
- **Interactive Web Interface:** Provides a user-friendly interface built with Streamlit.
- **PDF Report Generation:** Generates downloadable reports containing input measurements and prediction results.
- **Prediction History:** Stores previous predictions using SQLite.
- **CSV Export:** Allows users to download prediction history.
- **History Management:** Provides an option to clear stored prediction records.
- **Model Information:** Displays information about the machine learning algorithm and classification threshold.

## 🧪 Input Parameters

AquaSense uses the following nine features:

| Parameter | Description |
|---|---|
| pH | Acidity or alkalinity of water |
| Hardness | Concentration of dissolved calcium and magnesium |
| Solids | Total dissolved solids |
| Chloramines | Chloramine concentration |
| Sulfate | Sulfate concentration |
| Conductivity | Electrical conductivity of water |
| Organic Carbon | Organic carbon concentration |
| Trihalomethanes | Trihalomethane concentration |
| Turbidity | Cloudiness of water |

## 🤖 Machine Learning Methodology

### Algorithm

AquaSense uses a **Random Forest Classifier** for binary classification.

Random Forest is an ensemble learning algorithm that combines predictions from multiple decision trees to produce a final classification.

### Data Preprocessing

The preprocessing workflow includes:

- Handling missing values using median imputation.
- Separating input features and the target variable.
- Splitting the dataset into training and testing sets.
- Handling class imbalance through class weighting.

### Model Configuration

| Component | Configuration |
|---|---|
| Algorithm | Random Forest Classifier |
| Imputation | Median |
| Classification Type | Binary Classification |
| Target Variable | Potability |
| Classification Threshold | 0.52 |

### Prediction Logic

The model estimates the probability of each class.

The final prediction is determined using the selected classification threshold:

- Probability greater than or equal to 0.52: Potable
- Probability below 0.52: Not Potable

## 📊 Dataset Information

The project uses a water potability dataset containing:

- **Total Records:** 3,276
- **Input Features:** 9
- **Target Variable:** Potability
- **Target Classes:**
  - `0` – Not Potable
  - `1` – Potable

The dataset contains water quality measurements and corresponding potability labels.

## 📈 Model Evaluation

The selected model was evaluated using a held-out test dataset.

| Evaluation Metric | Result |
|---|---:|
| Accuracy | 65.24% |
| Potable Precision | 58.54% |
| Potable Recall | 37.50% |
| Potable F1-Score | 45.71% |
| Macro F1-Score | 60.08% |
| ROC-AUC | 66.60% |

These results indicate that the model provides a preliminary classification of water samples, but its predictive performance has limitations, particularly in identifying potable samples.

## 🖥️ Application Interface

AquaSense features a water-inspired interface using teal, ocean blue, aqua and muted turquoise colors.

The application includes:

1. Water parameter input form
2. Prediction results and probability display
3. Downloadable PDF report
4. Prediction history
5. CSV export and history management
6. Model information
7. About AquaSense section


## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning and preprocessing |
| Joblib | Model serialization and loading |
| Streamlit | Web application development |
| SQLite | Prediction history storage |
| ReportLab | PDF report generation |
| Matplotlib / Seaborn | Data visualization |

## 📁 Project Structure

```text
AquaSense/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
├── Water_Quality_Prediction.ipynb
├── water_quality_final_model.pkl
├── aqua_sense_evaluation.json
│
├── dataset/
│   └── water_potability.csv
│
├── models/
│   ├── best_water_quality_model.pkl
│   ├── decision_tree.pkl
│   ├── logistic_regression.pkl
│   ├── random_forest.pkl
│   └── water_quality_model.pkl
│
└── outputs/
    ├── decision_tree_feature_importance.csv
    ├── model_comparison.csv
    └── random_forest_feature_importance.csv
```


## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/hasini8-debug/AquaSense
```

### 2. Navigate to the project directory

```bash
cd AquaSense
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

**Note:** Ensure that `water_quality_final_model.pkl` is present in the same directory as `app.py`.

## 🔮 Future Enhancements

Potential improvements include:

- Improving model performance through additional data and evaluation.
- Incorporating more comprehensive water quality datasets.
- Adding visual analytics for prediction history.
- Providing more detailed explanations of prediction results.
- Exploring additional model interpretability techniques.

## ⚠️ Limitations and Disclaimer

AquaSense is an educational and machine-learning-based water quality screening application.

Its predictions and probability estimates are based on patterns learned from the training dataset. They do not represent certified laboratory measurements or guarantee drinking-water safety.

AquaSense must not replace professional water quality analysis, laboratory testing or regulatory assessments.

## 👩‍💻 Author

**Hasini J**

Computer Science and Engineering Student

Developed as a machine learning and web application project.

---

⭐ If you find this project interesting, consider giving the repository a star!
