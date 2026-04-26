# Data Science Portfolio

Welcome! This is a living portfolio of my data science work — a space where I document projects, experiment with new techniques, and track my growth as a data scientist. It spans everything from foundational Python programming to machine learning, deep learning, and natural language processing, and will continue to evolve as I take on new challenges and domains.

---

## What's Here

### Stellenbosch University — Data Science Bootcamp

A structured programme that built my core data science skill set from the ground up across three levels. Each project uses real-world datasets and tackles a different area of the field.

#### Level 1 — Python Fundamentals

| Project | Description | Key Concepts |
|---------|-------------|--------------|
| Finance Calculators | Command-line tool for computing investment returns (simple & compound interest) and bond repayments | Variables, control flow, input validation |
| Task Manager | Multi-user task management system with role-based access control, reporting, and file-based persistence | OOP, file I/O, authentication, exception handling |

#### Level 2 — Data Analytics and Exploration

| Project | Description | Key Concepts |
|---------|-------------|--------------|
| Bookstore Inventory (ShelfTrack) | SQLite-backed inventory management system for a bookstore with relational tables for books and authors, and a text-based menu for CRUD operations | SQL, SQLite, relational databases, CRUD |
| Automobile EDA | Exploratory data analysis on a 205-vehicle dataset — cleaning, visualisation, and comparison of price, fuel efficiency, engine size, and body style across manufacturers | EDA, data cleaning, Pandas, Matplotlib, Seaborn |

#### Level 3 — Machine Learning

| Project | Description | Key Concepts |
|---------|-------------|--------------|
| House Price Prediction | Multiple linear regression model predicting sale prices on the Ames Housing dataset (2,930 properties, 81 features) | Linear regression, train/test split, MSE, R² |
| Customer Churn Prediction | End-to-end ML pipeline predicting telecom customer churn using Logistic Regression and Random Forest on 7,000+ records | Classification, feature scaling, precision/recall/F1 |
| US Arrests Clustering & PCA | Unsupervised analysis of crime data across 50 US states using PCA, K-Means, and hierarchical clustering | Dimensionality reduction, silhouette analysis, dendrograms |
| LSTM Slogan Generator | Bidirectional LSTM trained on 6,000+ business slogans to generate and classify slogans by industry | Deep learning, embeddings, sequence modelling, Keras |
| Sentiment Analysis | NLP pipeline analysing sentiment in 28,000+ Amazon product reviews using spaCy and TextBlob | Text preprocessing, polarity/subjectivity, word vectors |

---

## Tech Stack

**Languages:** Python 3 (scripts & Jupyter Notebooks)

**Core Libraries:**

- **Data:** Pandas, NumPy, SQLite
- **ML:** Scikit-learn (regression, classification, clustering, PCA)
- **Deep Learning:** TensorFlow / Keras
- **NLP:** spaCy, TextBlob
- **Visualisation:** Matplotlib, Seaborn
- **Statistics:** SciPy

---

## Repository Structure

```
DataSciencePortfolio/
├── Stellenbosch University/
│   ├── Level 1 - Python for Data Science/
│   │   ├── Finance Calculators
│   │   └── Task Manager
│   ├── Level 2 - Data Analytics and Exploration/
│   │   ├── Bookstore Inventory (ShelfTrack) — SQLite CRUD system
│   │   └── Automobile EDA — exploratory data analysis
│   └── Level 3 - Machine Learning/
│       ├── Linear Regression — Ames housing prices
│       ├── Machine Learning — telco customer churn
│       ├── Unsupervised ML — clustering & PCA
│       ├── Neural Networks — LSTM slogan generation
│       └── NLP Applications — Amazon review sentiment
└── README.md
```

New project folders will be added at the top level as I explore independent work, competitions, and other areas of interest.

---

## Getting Started

```bash
git clone https://github.com/<your-username>/DataSciencePortfolio.git
cd DataSciencePortfolio

pip install numpy pandas scikit-learn matplotlib seaborn scipy tensorflow spacy spacytextblob tabulate

python -m spacy download en_core_web_md
```

Open any `.ipynb` file with Jupyter Notebook or JupyterLab. The neural networks project runs best on **Google Colab** for GPU support.

---

## Contact

Annelli — [annelli.deyzel@gmail.com](mailto:annelli.deyzel@gmail.com)
