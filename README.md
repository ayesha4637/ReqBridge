# ReqBridge – AI-Powered Requirements Engineering Assistant

<p align="center">
  <strong>Transforming Software Requirements into Structured Specifications with AI</strong>
</p>

<p align="center">
  <a href="https://reqbridge.netlify.app/"><strong>Live Application</strong></a> |
  <a href="https://github.com/ayesha4637/ReqBridge"><strong>GitHub Repository</strong></a>
</p>

---

## Overview

**ReqBridge** is an AI-powered Requirements Engineering Assistant designed to simplify and improve the software requirements engineering process.

It helps clients and software development teams organize software requirements through machine learning classification, AI-generated clarification questions, administrator review, and automated Software Requirements Specification (SRS) generation.

The system combines classical machine learning techniques with Generative AI to transform submitted requirements into structured and understandable documentation.

## Live Application

**Access ReqBridge:** https://reqbridge.netlify.app/

The application is deployed using the following cloud infrastructure:

| Component | Technology | Deployment |
|---|---|---|
| Frontend | React | Netlify |
| Backend | Python, FastAPI | Render |
| Database | MongoDB | MongoDB Atlas |
| AI Integration | Groq API | External API |
| Machine Learning | Scikit-learn | Backend integration |

## Key Features

- **Project Management:** Create and manage software projects.
- **Requirement Submission:** Submit individual software requirements associated with projects.
- **Functional/Non-Functional Classification:** Automatically classify requirements using machine learning.
- **Ethical Classification:** Predict ethical categories associated with software requirements.
- **AI-Powered Clarification:** Generate follow-up questions to identify missing or unclear requirement information.
- **Clarification Responses:** Allow users to provide additional information.
- **Administrator Approval:** Review and approve submitted requirements.
- **SRS Generation:** Generate structured Software Requirements Specification documents from approved requirements and available clarification information.

## System Workflow

1. **Project Creation** – Users create a software project.
2. **Requirement Submission** – Users submit individual requirements.
3. **AI Classification** – Machine learning models classify requirements.
4. **Clarification Generation** – Groq-powered AI generates follow-up questions.
5. **Clarification Response** – Users provide additional information.
6. **Administrator Approval** – Administrators review and approve requirements.
7. **SRS Generation** – The system generates a structured SRS document.

## Technology Stack

### Frontend
- React
- JavaScript
- HTML5
- CSS3

### Backend
- Python 3.11
- FastAPI
- Pydantic

### Database
- MongoDB Atlas

### Artificial Intelligence and Machine Learning
- Scikit-learn
- TF-IDF Vectorization
- Logistic Regression
- Linear Support Vector Machine (Linear SVM)
- Groq API (Large Language Model)

### Data Processing and Model Storage
- Pandas
- NumPy
- Joblib

### Document Generation
- Python-docx

### Development and Deployment
- Git
- GitHub
- Visual Studio Code
- Miniconda
- Netlify
- Render
- MongoDB Atlas

## Machine Learning Implementation

ReqBridge implements two machine learning classification tasks using TF-IDF feature extraction.

### 1. Functional and Non-Functional Classification

- **Algorithm:** Logistic Regression
- **Feature Extraction:** TF-IDF
- **N-gram Range:** Unigrams and Bigrams
- **Maximum Features:** 20,000
- **Class Balancing:** Balanced Class Weights

The Logistic Regression model was selected after comparison with Linear SVM.

| Metric | Result |
|---|---:|
| Accuracy | 76.93% |
| Macro Precision | 75% |
| Macro Recall | 77% |
| Macro F1-score | 75.75% |

### 2. Ethical Requirement Classification

- **Algorithm:** Linear SVM
- **Feature Extraction:** TF-IDF
- **N-gram Range:** Unigrams and Bigrams
- **Maximum Features:** 20,000
- **Class Balancing:** Balanced Class Weights

The Linear SVM model was selected after comparison with Logistic Regression.

| Metric | Result |
|---|---:|
| Accuracy | 48.65% |
| Macro Precision | 31% |
| Macro Recall | 32% |
| Macro F1-score | 29.66% |

The ethical classifier predicts categories including:

- Transparency
- Human Autonomy
- Accountability
- Fairness
- Bias
- Privacy
- Accessibility
- Sustainability
- User Consent

**Note:** Ethical classification is a prediction aid, not a formal ethical or regulatory compliance assessment.

## Dataset

The project uses a PROMISE-based ethical requirements dataset.

| Dataset Information | Value |
|---|---:|
| Original Records | 3,677 |
| Cleaned Records | 3,652 |
| Removed Records | 25 |
| Unique Projects | 88 |
| Final Features | 7 |

### Data Preprocessing

The preprocessing workflow includes:

- Duplicate removal
- Empty-record removal
- Text normalization
- Label cleaning
- Lowercase conversion
- Punctuation removal
- Binary Functional/Non-Functional label creation

### Dataset Splitting

The dataset was divided using project-level GroupShuffleSplit to reduce data leakage.

| Dataset | Records | Projects |
|---|---:|---:|
| Training | 2,577 | 70 |
| Testing | 1,075 | 18 |

**Configuration:**
- Test Size: 20%
- Random State: 42
- Grouping Variable: ProjectID

## Generative AI Integration

ReqBridge integrates a Groq-hosted Large Language Model to support:

- Generating clarification questions for submitted requirements.
- Identifying missing or insufficient requirement information.
- Assisting in structured SRS document generation.

Machine learning models handle requirement classification, while the language model supports clarification and document generation.

Administrator review remains an important part of the workflow to ensure that generated content is checked before final acceptance.

## Application Architecture

ReqBridge follows a modular, layered architecture that separates application responsibilities.

The architecture includes:

- **Presentation Layer:** User interface and application interaction.
- **Application Layer:** Application services and workflow coordination.
- **Domain Layer:** Core business entities and interfaces.
- **Infrastructure Layer:** Database access, AI integration, machine learning, and document generation.
- **Core Layer:** Application configuration, logging, and shared functionality.

The React frontend communicates with the FastAPI backend, which handles application logic, database operations, machine learning predictions, and Groq API integration.

## Project Structure

The project follows a modular structure:

```text
ReqBridge/
│
├── frontend/
│   └── React application
│
├── src/
│   └── reqbridge/
│       ├── core/
│       ├── domain/
│       │   ├── entities/
│       │   └── interfaces/
│       ├── application/
│       │   └── services/
│       ├── infrastructure/
│       │   ├── ai/
│       │   ├── ml/
│       │   └── document/
│       └── presentation/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── models/
│
├── notebooks/
├── scripts/
├── tests/
├── docs/
│
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Installation and Local Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- MongoDB Atlas account
- Groq API key
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/ayesha4637/ReqBridge.git

cd ReqBridge
```

### 2. Set Up the Python Environment

```bash
conda create -n cs451-ai python=3.11

conda activate cs451-ai
```

### 3. Install Backend Dependencies

```bash
pip install -e ".[dev]"
```

### 4. Configure Environment Variables

Create your local `.env` file using the provided `.env.example`.

Configure the required application settings, MongoDB Atlas connection, and Groq API credentials according to the project's configuration.

**Important:** Never commit your `.env` file, database credentials, or API keys to GitHub.

### 5. Set Up the Frontend

```bash
cd frontend

npm install
```

Start the frontend using the development script configured in `package.json`.

### 6. Run the Backend

Start the FastAPI application using the configured Uvicorn entry point for the project.

## Testing

The project includes testing for application functionality and backend components.

The machine learning models were evaluated using:

- Accuracy
- Precision
- Recall
- Macro F1-score
- Classification reports
- Confusion matrices

User evaluation was conducted with three testers, achieving an overall average rating of **4.375/5 (87.5%)**.

## Limitations and Future Improvements

Current limitations include:

- Imbalanced ethical requirement categories affecting classification performance.
- Limited contextual understanding of TF-IDF-based classification.
- Potential inaccuracies in AI-generated clarification questions and SRS content.
- Limited user evaluation involving three participants.

### Planned Improvements

- Expand the ethical requirements dataset.
- Improve classification of minority ethical categories.
- Explore contextual language models.
- Improve clarification and administrator approval workflows.
- Conduct larger-scale user evaluations.
- Evaluate Generative AI quality, response time, cost, and failure cases.

## Responsible AI and Security

ReqBridge incorporates human oversight into its requirements engineering workflow.

- Administrator review before SRS generation.
- Verification of machine learning predictions.
- Review of AI-generated content.
- Protection of user information and API credentials.
- Ethical predictions are treated as assistance rather than formal compliance decisions.

## Team Members

| Member | Role |
|---|---|
| **Ayesha Sadiqa** | Team Lead – AI/ML, Backend Development, Requirements Analysis, Testing and Documentation |
| **Khadija Bibi** | Frontend Development and Web Application Integration |

**Supervisor:** Prof. Dr. Ahmed Mustafa

**Department:** Software Engineering  
**Institution:** International Islamic University Islamabad  
**Course:** CS-451 Artificial Intelligence  
**Project Track:** Track B – Product Development

## Acknowledgements

This project was developed as part of the CS-451 Artificial Intelligence course at the International Islamic University Islamabad.

We acknowledge the Scikit-learn documentation, PROMISE-based ethical requirements dataset, Groq API, and the open-source technologies used in the development of ReqBridge.

---

<p align="center">
  <strong>ReqBridge</strong><br>
  AI-Powered Requirements Engineering Assistant
</p>

<p align="center">
  <a href="https://reqbridge.netlify.app/">Live Application</a> ·
  <a href="https://github.com/ayesha4637/ReqBridge">GitHub Repository</a>
</p>
