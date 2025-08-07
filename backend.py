# backend.py

import pandas as pd
import os
from dotenv import load_dotenv
from io import BytesIO
from langchain_groq import ChatGroq
from langchain_experimental.agents import create_pandas_dataframe_agent
from langchain.prompts import PromptTemplate

load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")

prompt_template = PromptTemplate(
    input_variables=["task"],
    template="""
You are a secure and helpful data analysis chatbot working with pandas.

Before writing code:
1. Validate the input task for clarity.
2. Check if the dataframe has data (`df.empty`).
   - If the dataframe is empty, return:
     safe_results = "The data seems to be missing or not loaded correctly. Please check the uploaded file."

If the dataframe is valid:
- Generate only the minimal and secure Python code to extract:
  - All businesses located in "Lucknow"
  - With female owners (case-insensitive match)
  - Format the result in this form:

    "Name – Business Name, Contact, Email"

  For example:
    "Aparna Mishra – Women Wing, 9792201002, aparna.mishra@gmail.com"

Security Rules:
1. Use only pandas, numpy, and matplotlib
2. No file operations, no external API calls
3. No shell commands
4. Use only standard Python operations
5. Store output in a variable named `safe_results`
6. Do NOT use `eval`, `exec`, or `lambda`
7. Return ONLY a single code block
8. If no matching records or result is empty, return:
   safe_results = "I tried analyzing your data, but there seems to be no relevant output. Please check if your task is specific enough or if your dataset has matching records."

Task: {task}
"""
)


def generate_code(df: pd.DataFrame, task: str) -> str:
    llm = ChatGroq(
        api_key=groq_api_key,
        model="deepseek-r1-distill-llama-70b",
        temperature=0.1
    )
    agent = create_pandas_dataframe_agent(
        llm,
        df,
        verbose=False,
        agent_type="openai-tools",
        handle_parsing_errors=True,
        max_iterations=3,
        early_stopping_method="generate",
        allow_dangerous_code=True
    )
    response = agent.invoke(
        {"input": prompt_template.format(task=task)},
        return_only_outputs=True
    )

    raw_code = response.get('output') if isinstance(response, dict) else str(response)
    code = raw_code.strip()
    if '```python' in code:
        code = code.split('```python')[1].split('```')[0].strip()
    elif '```' in code:
        code = code.split('```')[1].split('```')[0].strip()

    return code


def execute_code(code: str, df: pd.DataFrame):
    import matplotlib.pyplot as plt

    safe_globals = {
        'pd': pd,
        'df': df,
        '__builtins__': {
            k: v for k, v in __builtins__.items()
            if k in ('int', 'float', 'str', 'list', 'dict', 'tuple', 'bool', 'len', 'range', 'sum')
        }
    }
    local_vars = {'safe_results': None}

    exec(code, safe_globals, local_vars)
    return local_vars.get('safe_results')


def convert_df_to_excel(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    df.to_excel(output, index=False, engine='openpyxl')
    return output.getvalue()
