# app.py

import streamlit as st
import pandas as pd
import warnings
import uuid
from langchain_core.messages import HumanMessage, AIMessage
from backend import generate_code, execute_code, convert_df_to_excel

warnings.filterwarnings("ignore")

# --------------------- Session Setup ---------------------
def generate_thread_id():
    return str(uuid.uuid4())

if 'chat_threads' not in st.session_state:
    st.session_state.chat_threads = []

if 'thread_id' not in st.session_state:
    thread_id = generate_thread_id()
    st.session_state.thread_id = thread_id
    st.session_state.chat_threads.append(thread_id)

if 'message_history' not in st.session_state:
    st.session_state.message_history = {}

if st.session_state.thread_id not in st.session_state.message_history:
    st.session_state.message_history[st.session_state.thread_id] = []

# --------------------- Thread Functions ---------------------
def reset_chat():
    new_thread = generate_thread_id()
    st.session_state.thread_id = new_thread
    st.session_state.chat_threads.append(new_thread)
    st.session_state.message_history[new_thread] = []

def get_current_messages():
    return st.session_state.message_history[st.session_state.thread_id]

def add_message_to_history(message):
    st.session_state.message_history[st.session_state.thread_id].append(message)

# --------------------- UI & Logic ---------------------
st.set_page_config(page_title="Secure Data Analysis with Groq", layout="centered")

st.sidebar.title("💬 Conversation Threads")
selected_thread = st.sidebar.selectbox(
    "Choose thread",
    st.session_state.chat_threads,
    index=st.session_state.chat_threads.index(st.session_state.thread_id)
)

if selected_thread != st.session_state.thread_id:
    st.session_state.thread_id = selected_thread

if st.sidebar.button("➕ Start New Thread"):
    reset_chat()

st.sidebar.warning("""
**Security Notice**  
This app executes AI-generated Python code.  
Only use with trusted data sources and in secure environments.
""")

st.title("🔐 Secure Data Analysis with Groq")

# --------------------- File Upload ---------------------
uploaded_file = st.file_uploader("Upload your Excel file", type=["xlsx"])

if not uploaded_file:
    st.info("📤 Please upload an Excel file to begin.")
    st.stop()

try:
    df = pd.read_excel(uploaded_file)
    st.subheader("📝 Editable Data Preview")
    edited_df = st.data_editor(df, use_container_width=True, num_rows="dynamic", key="editable_table")

    if edited_df.empty:
        st.warning("⚠️ Uploaded/edited data is empty.")
        st.stop()

    st.download_button(
        label="💾 Download Edited Excel File",
        data=convert_df_to_excel(edited_df),
        file_name="edited_data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
except Exception as e:
    st.error(f"❌ Failed to read Excel file: {str(e)}")
    st.stop()

# --------------------- Task Input ---------------------
st.markdown("### 📌 What analysis would you like to perform?")
task = st.chat_input("e.g., Filter businesses by location and owner gender")

# Show full chat
for msg in get_current_messages():
    if isinstance(msg, HumanMessage):
        st.chat_message("user").markdown(msg.content)
    elif isinstance(msg, AIMessage):
        st.chat_message("assistant").markdown(msg.content)

# --------------------- On New Task ---------------------
if task:
    st.chat_message("user").markdown(task)
    add_message_to_history(HumanMessage(content=task))

    with st.chat_message("assistant"):
        with st.spinner("🔍 Analyzing securely with Groq..."):
            try:
                code = generate_code(edited_df, task)
                add_message_to_history(AIMessage(content=f"🧠 **Generated Code:**\n```python\n{code}\n```"))
                st.success("✅ Code Generated")

                st.markdown("#### 🧠 Generated Code (Read Only):")
                st.code(code, language='python')

                result = execute_code(code, edited_df)

                if result is not None:
                    output_display = ""
                    if isinstance(result, pd.DataFrame):
                        st.dataframe(result)
                        output_display = result.to_string()
                    elif hasattr(result, 'figure'):
                        st.pyplot(result.figure)
                        output_display = "[Plot rendered]"
                    elif isinstance(result, str):
                        st.markdown(f"<div style='white-space: pre-wrap;'>{result}</div>", unsafe_allow_html=True)
                        output_display = result
                    elif isinstance(result, list):
                        st.text("\n".join(map(str, result)))
                        output_display = "\n".join(map(str, result))
                    else:
                        st.text(str(result))
                        output_display = str(result)

                    add_message_to_history(AIMessage(content=f"📊 **Result:**\n{output_display}"))
                else:
                    st.warning("⚠️ No output in `safe_results`.")
                    add_message_to_history(AIMessage(content="⚠️ No output stored in `safe_results`."))
            except Exception as err:
                error_msg = f"❌ Error: {str(err)}"
                st.error(error_msg)
                add_message_to_history(AIMessage(content=error_msg))
