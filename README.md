# AI Study Assistant — Agentic RAG-Based Learning Platform

An AI-powered study assistant that transforms static PDF study materials into an interactive learning experience using **Retrieval-Augmented Generation (RAG)** and **Agentic AI**.

The platform helps students understand study materials, practice questions, evaluate their answers, and prepare for examinations through AI-powered learning tools.

## 🚀 Key Features

- **PDF-Based Question Answering:** Ask questions and receive answers grounded in uploaded study materials, with source references.
- **Agentic AI:** An AI agent dynamically selects and executes tools according to the student's request.
- **Answer Evaluation:** Evaluates student answers and provides corrections and explanations.
- **Quiz Generation:** Generates multiple-choice quizzes from uploaded PDFs.
- **Flashcard Generation:** Creates topic-based flashcards for revision.
- **Concept Explanation:** Explains difficult concepts using relevant study material.
- **Mistake Analysis:** Evaluates incorrect answers and explains misunderstandings.
- **Study Plan Generation:** Creates structured study plans based on available learning materials.
- **Document Management:** Upload and delete PDF study materials.
- **Conversation Memory:** Maintains conversational context using persistent agent checkpoints.

## 🏗️ System Architecture

The application combines a Retrieval-Augmented Generation pipeline with an agentic tool-execution layer.

```text
                  Student
                     |
                     v
             Streamlit Frontend
                     |
                     v
               FastAPI Backend
                     |
                     v
                LangChain Agent
                     |
          +----------+-----------+
          |          |           |
          v          v           v
       RAG Tool   Quiz Tool   Other Tools
          |
          v
      PDF Processing
          |
          v
       Text Chunking
          |
          v
   HuggingFace Embeddings
          |
          v
        ChromaDB
          |
          v
     Similarity Search
          |
          v
    Cross-Encoder Reranking
          |
          v
       Gemini LLM
          |
          v
     Grounded Response
```

## 🧠 RAG Pipeline

The retrieval pipeline follows these steps:

1. Extract text from uploaded PDF documents.
2. Split extracted text into chunks using `RecursiveCharacterTextSplitter`.
3. Generate vector embeddings using HuggingFace.
4. Store embeddings and metadata in ChromaDB.
5. Retrieve relevant chunks using similarity search.
6. Rerank retrieved chunks using a Cross-Encoder model.
7. Pass the most relevant context to Gemini.
8. Generate an answer grounded in the retrieved study material.

The system also supports abstention when the required information cannot be found in the available study material.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| AI Agent Framework | LangChain |
| Agent Memory | LangGraph Checkpointing |
| Large Language Model | Google Gemini |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Reranking | Cross-Encoder |
| PDF Processing | PyPDF |
| Testing | Pytest |

## 📊 RAG Evaluation Results

The RAG pipeline was evaluated using a test dataset of 14 questions.

| Evaluation Metric | Result |
|---|---:|
| Evidence Retrieval Accuracy | 100% (11/11) |
| Answer Pass Rate | 100% (14/14) |
| Abstention Accuracy | 100% (3/3) |

**Evaluation methodology:** The system was evaluated on answerable and unanswerable questions. Answer quality was assessed using an LLM-as-a-judge approach.

**Note:** These results are based on a relatively small evaluation dataset and should not be interpreted as a guarantee of performance on unseen datasets.

## 📁 Project Structure

```text
AI-Study-Assistant/
│
├── data/
│   └── evaluation_questions.json
│
├── reports/
│   └── evaluation_results.json
│
├── src/
│   ├── __init__.py
│   ├── agent.py
│   ├── agent_tools.py
│   ├── answer_evaluator.py
│   ├── api.py
│   ├── embeddings.py
│   ├── evaluate_rag.py
│   ├── logger.py
│   ├── pdf_loader.py
│   ├── rag_pipeline.py
│   ├── reranker.py
│   ├── streamlit_app.py
│   ├── text_splitter.py
│   └── vector_store.py
│
├── tests/
│
├── .streamlit/
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sudip5611/AI-Study-Assistant.git
cd AI-Study-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your Gemini API key:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Never commit your actual API key to GitHub.

### 5. Start the FastAPI backend

```bash
uvicorn src.api:app
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run src/streamlit_app.py
```

Frontend URL:

`http://localhost:8501`

## 🧪 Running Tests

Run the test suite using:

```bash
pytest
```

## 🔮 Future Scope

- Expand evaluation datasets and introduce more comprehensive RAG metrics.
- Improve retrieval quality and contextual relevance.
- Add support for additional document formats.
- Introduce more advanced adaptive learning capabilities.

## 👨‍💻 Author

**Sudip Nandi**

B.Tech — Computational Mathematics

[GitHub Profile](https://github.com/sudip5611)

**Project Repository:** [AI Study Assistant](https://github.com/sudip5611/AI-Study-Assistant)

---

*Built to make learning from study materials more interactive, personalized, and efficient.*