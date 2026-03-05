import streamlit as st
import oracledb
import google.generativeai as genai
from sentence_transformers import SentenceTransformer

# --- Page Config ---
st.set_page_config(page_title="AI Librarian", page_icon="📚")
st.title("📚 Carey Business School AI Librarian")
st.write("Welcome! Ask me a question, and I will search our Oracle Vector Database to find the best book for you.")

# --- Load Models Efficiently ---
# @st.cache_resource ensures we don't reload the heavy AI models every time you click a button
@st.cache_resource
def load_models():
    genai.configure(api_key="YourGeminiAPIKey") # Replace with your real key!
    llm = genai.GenerativeModel('gemini-2.5-flash')
    embedder = SentenceTransformer('all-MiniLM-L6-v2')
    return llm, embedder

gemini_model, embed_model = load_models()

# --- Oracle Credentials ---
USER = "admin"
PASSWORD = "YourDBPassword"
DSN = "YourDBAlias_high"
W_PATH = "/Users/changmijung/Documents/sql_embedding/wallet" #Update directory path
W_PW = "YourWalletPassword"

# --- User Interface ---
user_query = st.text_input("What kind of book are you looking for today?", placeholder="e.g., I'm feeling stressed and want to get in shape.")

if st.button("Ask the Librarian"):
    if user_query:
        with st.spinner("Searching the database and analyzing titles..."):
            try:
                # 1. Connect & Retrieve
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

                # 2. Generate
                prompt = f"""
                You are a helpful librarian at Johns Hopkins Carey Business School. 
                A student asked: "{user_query}"
                
                Based ONLY on the following book titles found in our database, 
                recommend which one they should read and briefly explain why:
                
                {context}
                """
                response = gemini_model.generate_content(prompt)
                
                # 3. Display Results
                st.success("Here is your recommendation:")
                st.markdown(response.text)
                
                with st.expander("Show the raw database matches (Context)"):
                    st.text(context)

            except Exception as e:
                st.error(f"An error occurred: {e}")
    else:
        st.warning("Please enter a question first!")

