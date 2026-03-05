import oracledb
import google.generativeai as genai
from sentence_transformers import SentenceTransformer

# --- 1. SETUP ---
# Replace with your actual Gemini API Key
MY_NEW_KEY = "YourGeminiAPIKey"

genai.configure(api_key=MY_NEW_KEY)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')


# Oracle Credentials
USER, PASSWORD, DSN = "admin", "YourCLoudDBPassword", "YourDBAlias_high"
W_PATH, W_PW = "/Users/changmijung/Documents/sql_embedding/wallet", "YourWalletPassword" #Update directory path

# Load the same Embedding model we used for the DB
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

def get_rag_response(user_query):
    # --- 2. RETRIEVE from Oracle ---
    conn = oracledb.connect(user=USER, password=PASSWORD, dsn=DSN, 
                            config_dir=W_PATH, wallet_location=W_PATH, wallet_password=W_PW)
    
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
    
    
    # Format the titles for the AI
    context = "\n".join([row[0].read() for row in rows])

    conn.close()
    # --- 3. GENERATE with AI ---
    prompt = f"""
    You are a helpful librarian at Johns Hopkins Carey Business School. 
    A student asked: "{user_query}"
    
    Based ONLY on the following book titles found in our database, 
    recommend which one they should read and briefly explain why:
    
    {context}
    """
    
    response = gemini_model.generate_content(prompt)
    return response.text

# --- TEST IT ---
print("🤖 AI Librarian is thinking...")
answer = get_rag_response("I'm feeling stressed and want to get in shape.")
print("\n" + answer)