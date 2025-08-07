# 🔐 Secure Data Analysis with Groq (Streamlit + LangChain)

This Streamlit app securely analyzes uploaded Excel data using Groq's LLM (via LangChain), generates Python code using natural language queries, and safely executes the code using `pandas`.

It supports multi-threaded chat history, allowing users to retain and revisit previous analysis sessions.

---

## 📂 Project Structure


├── app.py # Streamlit frontend UI
├── backend.py # Secure code generation & execution logic
├── excel.py # (Optional) Excel helper functions (not used in main flow)
├── business_data_separated.xlsx # Example Excel sheet
├── .env # API key for Groq (should not be committed)
├── requirements.txt # Python dependencies
├── README.md # This documentation
└── venv/ # Python virtual environment (ignored in Git)



---

## ⚙️ Features

- ✅ Upload and preview any Excel `.xlsx` file  
- ✅ Ask data analysis questions in natural language  
- ✅ Code is generated and executed securely (no `eval`, `exec`, `os`, etc.)
- ✅ Multi-threaded conversation (stored using UUIDs)
- ✅ Supports downloading modified Excel files
- ✅ Built-in security warnings and code restrictions

---

## 🔧 Installation

1. **Clone the repository**

```bash
git clone https://github.com/your-username/secure-groq-data-analyzer.git
cd secure-groq-data-analyzer

2. **Create a virtual environment**

```bash

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

3. Install dependencies

pip install -r requirements.txt

4. Set up environment variables

Create a .env file in the root directory:

GROQ_API_KEY=your_groq_api_key_here

🚀 Run the App

streamlit run app.py
🧪 How to Use

    Upload an .xlsx Excel file.

    View and optionally edit the dataset in the interactive data editor.

    In the chat input, enter your analysis query.

        Example: "Show all businesses located in Lucknow with female owners"

    The app:

        Generates safe Python code via Groq LLM.

        Executes the code securely with access to pandas, numpy, and matplotlib only.

    Results (table, text, or plot) are displayed.

    All analysis is saved under a unique chat thread ID.

    Switch or reset threads from the sidebar.

👩‍💻 Author

Sneha Gupta
Created: 16/04/2025
License: MIT