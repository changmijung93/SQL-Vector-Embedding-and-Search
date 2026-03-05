import oracledb
import os

# 1. Your Credentials
USER = "ADMIN"
PASSWORD = "YourDBPassword"
# This is the "Alias" from your tnsnames.ora (e.g., 'jhu_db_high')
DB_ALIAS = "YourDBAlias_high" 

# 2. Path to your Wallet folder
# Using os.path.expanduser ensures the path is correct on your Mac
WALLET_PATH = os.path.expanduser("~/Documents/SQL_Embedding/wallet")    #The directory path should be updated. 
WALLET_PW = "YourWalletPassword"

try:
    # 3. Connect using the Wallet
    conn = oracledb.connect(
        user=USER,
        password=PASSWORD,
        dsn=DB_ALIAS,
        config_dir=WALLET_PATH,      # Where tnsnames.ora lives
        wallet_location=WALLET_PATH # Where ewallet.pem lives
       # wallet_password=WALLET_PW    # The password you created when downloading the wallet
    )
    
    print("✅ Success! Connected to Oracle Cloud via Wallet.")
    
    # Simple test query
    cursor = conn.cursor()
    cursor.execute("SELECT sysdate FROM dual")
    for row in cursor:
        print(f"Database Time: {row[0]}")

except Exception as e:
    print(f"❌ Connection Failed: {e}")