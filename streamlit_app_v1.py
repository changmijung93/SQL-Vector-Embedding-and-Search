import streamlit as st
import oracledb
import google.generativeai as genai
from sentence_transformers import SentenceTransformer

# --- Page Config ---
st.set_page_config(page_title="AI Librarian", page_icon="📚", layout="centered")
st.title("📚 Carey Business School AI Librarian")
st.caption("Ask me a question, and I'll search our Oracle Vector Database to find the best book for you!")

# --- Load Models Efficiently ---
@st.cache_resource
def load_models():
    # 🚨 Replace with your actual working key
    genai.configure(api_key="Your Google AI Studio API Key") 
    llm = genai.GenerativeModel('gemini-2.5-flash')
    embedder = SentenceTransformer('all-MiniLM-L6-v2')
    return llm, embedder

gemini_model, embed_model = load_models()

# --- Oracle Credentials ---
USER = "admin"
PASSWORD = "YourDBPassword" # Replace if needed
DSN = "YourDBAlias_high"
W_PATH = "/Users/changmijung/Documents/sql_embedding/wallet"
W_PW = "YourWalletPassword"     # Replace if needed

# --- Initialize Chat History ---
# This tells Streamlit to remember the conversation even when the page refreshes
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Chat Input & Logic ---
if user_query := st.chat_input("What kind of book are you looking for today?"):
    
    # 1. Display user message in chat
    with st.chat_message("user"):
        st.markdown(user_query)
    
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_query})

    # 2. AI Response Generation
    with st.chat_message("assistant"):
        with st.spinner("Searching the database..."):
            try:
                # Retrieve from Oracle
                conn = oracledb.connect(user=USER, password=PASSWORD, dsn=DSN, config_dir=W_PATH, wallet_location=W_PATH, wallet_password=W_PW)
                query_vec = str(embed_model.encode(user_query).tolist())
                
                sql = """
                    SELECT ORIGINAL_TEXT 
                    FROM DOCUMENT_EMBEDDINGS 
                    ORDER BY VECTOR_DISTANCE(EMBED_VEC, :1, COSINE)
                    FETCH FIRST 3 ROWS ONLY
                """
                cursor = conn.cursor()
                cursor.execute(sql, [query_vec])
                rows = cursor.fetchall()
                context = "\n".join([row[0].read() for row in rows])
                conn.close()

                # Generate AI Response
                prompt = f"""
                You are a helpful librarian at Johns Hopkins Carey Business School. 
                A student asked: "{user_query}"
                
                Based ONLY on the following book titles found in our database, 
                recommend which one they should read and briefly explain why. 
                Keep it conversational and friendly.
                
                {context}
                """
                response = gemini_model.generate_content(prompt)
                
                # Display the response
                st.markdown(response.text)
                
                # Show the exact database matches in a neat dropdown
                with st.expander("🔍 View Database Matches (RAG Context)"):
                    st.text(context)
                
                # Add AI response to history
                st.session_state.messages.append({"role": "assistant", "content": response.text})

            except Exception as e:
                st.error(f"An error occurred: {e}")