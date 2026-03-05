import oracledb
from sentence_transformers import SentenceTransformer

# --- SETUP ---
USER, PASSWORD, DSN = "admin", "YourDBPassword", "YourDBAlias_high"
W_PATH, W_PW = "/Users/changmijung/Documents/sql_embedding/wallet", "YourWalletPassword" #update directory path

print("⏳ Initializing AI Engine...")
model = SentenceTransformer('all-MiniLM-L6-v2')
conn = oracledb.connect(user=USER, password=PASSWORD, dsn=DSN, 
                        config_dir=W_PATH, wallet_location=W_PATH, wallet_password=W_PW)

def search_interface():
    print("\n" + "="*40)
    print("📚 WELCOME TO THE SMART BOOK SEARCH")
    print("="*40)
    
    while True:
        user_input = input("\nWhat are you looking for? (or type 'exit' to quit): ")
        if user_input.lower() == 'exit':
            break
            
        genre_input = input("Any specific genre? (Leave blank for all): ").strip()
        # Convert empty string to None for Oracle
        final_genre = genre_input if genre_input != "" else None

        # 1. Generate the vector for the user's query
        query_vec = str(model.encode(user_input).tolist())

        # 2. Build the SQL with clear placeholders :1, :2, :3
        sql = """
            SELECT ORIGINAL_TEXT, 
                   VECTOR_DISTANCE(EMBED_VEC, :1, COSINE) as distance
            FROM DOCUMENT_EMBEDDINGS
            WHERE (:2 IS NULL OR LOWER(GENRE) = LOWER(:3))
            ORDER BY distance
            FETCH FIRST 3 ROWS ONLY
        """

        cursor = conn.cursor()
        # We pass final_genre twice: once for the NULL check (:2) and once for the match (:3)
        cursor.execute(sql, [query_vec, final_genre, final_genre])
        results = cursor.fetchall()

        # 3. Display Results
        print("\n--- Top Matches ---")
        if not results:
            print("No matches found for that criteria.")
        else:
            for i, (text, score) in enumerate(results, 1):
                relevance = (1 - score) * 100 
                print(f"{i}. {text} (Relevance: {relevance:.1f}%)")

try:
    search_interface()
except Exception as e:
    print(f"❌ An error occurred: {e}")
finally:
    conn.close()
    print("\nGoodbye!")