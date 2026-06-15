# Automated Student Answer Scoring (ASAG)

An automated subjective answer grading and analysis application built with **Flask**, **PyTorch**, and **HuggingFace Transformers (BERT)**. The system evaluates a student's answer relative to a question and a reference answer, predicting a similarity score, assigning a letter grade, and generating constructive feedback.

## 🚀 Features

- **BERT-Based Grading Engine:** Leverages a fine-tuned `bert-base-uncased` sequence classification model to grade similarity between student answers and reference answers.
- **User Authentication:** Secure user registration and login system with encrypted password hashing.
- **Dashboard Statistics:** Displays total predictions, average scores, and highest/lowest performance logs with historical charts.
- **Interactive Grading Form:** Evaluates questions, reference answers, and student answers on-the-fly.
- **History Tracking:** Paginated prediction logs with records of previous evaluations and the ability to delete entries.
- **API Endpoint:** Integratable REST API endpoint (`/api/predict`) for remote grading integration.

---

## 🛠️ Tech Stack

- **Frontend:** HTML5, Jinja2 Templates, Bootstrap CSS
- **Backend:** Flask, Flask-SQLAlchemy (SQLite Database), Flask-Login
- **Machine Learning:** PyTorch, Hugging Face Transformers (`transformers` library), NumPy

---

## 📋 Prerequisites

- **Python 3.8+** (Tested on Python 3.11/3.14)
- **Pip** package manager

---

## ⚙️ Installation & Setup

1. **Clone or Download the Repository:**
   ```bash
   cd Subjective-Answer-analysis-using-Machine-Learning
   ```

2. **Navigate to the Frontend Directory:**
   ```bash
   cd Frontend
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add the Model Weights File:**
   Ensure the trained model file `best_asag_model.pt` is placed in the `Frontend/` directory.
   *(Note: This file is excluded from Git tracking due to its large size [1.3 GB])*

---

## 💻 Running the Application

To run the Flask development server:

1. Run the main script from the `Frontend` directory:
   ```bash
   python app.py
   ```
2. Open your browser and navigate to:
   **`http://127.0.0.1:5000`**

---

## 📡 API Usage

The system exposes a REST API endpoint for automated answer grading.

### **POST** `/api/predict`
Requires user authentication.

#### **Request Body (JSON):**
```json
{
  "question": "What is the primary function of mitochondria?",
  "reference_answer": "Mitochondria generate most of the chemical energy needed to power the cell's biochemical reactions, stored as ATP.",
  "student_answer": "Mitochondria produce ATP which acts as energy for cell functions."
}
```

#### **Response Body (JSON):**
```json
{
  "score": 0.885,
  "score_percentage": 88.5,
  "grade_letter": "B",
  "grade_description": "Good",
  "feedback": "Good job! Your answer shows solid understanding with minor areas for improvement."
}
```

---

## 📂 Project Structure

```
├── BACKEND/
│   └── answer-evaluation (1).ipynb   # Jupyter Notebook containing Model Training & Evaluation logic
├── Frontend/
│   ├── instance/                     # Local SQLite Database storage
│   ├── templates/                    # Jinja2 HTML Templates
│   ├── app.py                        # Core Flask Application Server & Routing
│   ├── models.py                     # Database schemas (Users & Predictions)
│   ├── utils.py                      # ASAGPredictor Class & ML Inference Logic
│   ├── best_asag_model.pt            # Fine-tuned model weights (1.3 GB - Local only)
│   └── requirements.txt              # Project package dependencies
└── .gitignore                        # Standard Git exclusion file
```

---

## 📝 License

This project is licensed under the MIT License.
