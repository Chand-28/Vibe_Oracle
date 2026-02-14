import pandas as pd
from web3 import Web3
from sentiment_engine import analyze_vibe
import time

# 1. Connect to local blockchain (Anvil)
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

# 2. Oracle Configuration (Anvil's first account)
ORACLE_ADDRESS = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"

# 3. Contract Configuration
CONTRACT_ADDRESS = "0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512"

# Removed the extra set of brackets around the ABI
ABI = [
    {"inputs": [], "stateMutability": "nonpayable", "type": "constructor"},
    {
        "anonymous": False,
        "inputs": [
            {"indexed": False, "internalType": "uint256", "name": "newScore", "type": "uint256"},
            {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"}
        ],
        "name": "SentimentUpdated",
        "type": "event"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_score", "type": "uint256"}],
        "name": "updateSentiment",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "owner",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "sentimentScore",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]

def push_to_blockchain(score):
    if not w3.is_connected():
        print("Error: Not connected to Anvil!")
        return

    contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)
    nonce = w3.eth.get_transaction_count(ORACLE_ADDRESS)
    
    # Build the transaction
    tx = contract.functions.updateSentiment(int(score)).build_transaction({
        'from': ORACLE_ADDRESS,
        'nonce': nonce,
        'gas': 100000,
        'gasPrice': w3.to_wei('5', 'gwei')
    })
    
    # Sign and Send
    signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print(f"✅ Data Pushed! Tx Hash: {w3.to_hex(tx_hash)}")

if __name__ == "__main__":
    print("🚀 Starting Oracle Bridge...")
    
    try:
        # Load the latest news from your CSV
        df = pd.read_csv('bitcoin_sentiments_21_24.csv')
        
        # Take the last 5 rows to simulate "fresh" news
        latest_news = df['Short Description'].tail(5).tolist()
        
        print(f"Analysing {len(latest_news)} recent headlines...")
        score = analyze_vibe(latest_news)
        
        print(f"Final Sentiment: {score}/100. Sending to blockchain...")
        
        # ACTIVATE: Now it actually sends the data
        push_to_blockchain(score)
        
    except FileNotFoundError:
        print("Error: bitcoin_sentiments_21_24.csv not found!")
    except Exception as e:
        print(f"An error occurred: {e}")