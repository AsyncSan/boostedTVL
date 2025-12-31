"""
Calculate TVL for Boosted USDC Market on Monad Mainnet
Simple test script to demonstrate TVL calculation

This script can be run standalone without any config imports.
"""

import os
from web3 import Web3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# RPC Configuration
MONAD_RPC_URL = os.getenv("MONAD_MAINNET_RPC_URL", "https://rpc.monad.xyz")

# Contract Addresses (Monad Mainnet)
BOOSTED_USDC_PTOKEN = "0x085FbF880F88f861B8A09e6aaB1E4618d79Ba1D4"  # Morpho Boosted USDC pToken
ORACLE_ADDRESS = "0x42D5B37CD3682eDD0a3dBb242C579bDCB108f47C"  # SimplePriceOracle
USDC_DECIMALS = 6

# ABIs (only functions needed for TVL)
PTOKEN_ABI = [
    {
        "inputs": [],
        "name": "getCash",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "totalBorrows",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]

ORACLE_ABI = [
    {
        "inputs": [{"internalType": "address", "name": "pToken", "type": "address"}],
        "name": "getUnderlyingPrice",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]


def calculate_boosted_usdc_tvl():
    """Calculate TVL for Boosted USDC market on Monad."""
    
    print("=" * 60)
    print("Boosted USDC TVL Calculator (Monad Mainnet)")
    print("=" * 60)
    
    # Connect to Monad RPC
    w3 = Web3(Web3.HTTPProvider(MONAD_RPC_URL))
    
    if not w3.is_connected():
        print("❌ Failed to connect to Monad RPC")
        return
    
    print(f"✅ Connected to Monad Mainnet (Chain ID: {w3.eth.chain_id})")
    print()
    
    try:
        # 1. Get pToken contract
        p_token_contract = w3.eth.contract(
            address=Web3.to_checksum_address(BOOSTED_USDC_PTOKEN),
            abi=PTOKEN_ABI
        )
        
        print(f"📊 Fetching data from pToken: {BOOSTED_USDC_PTOKEN}")
        
        # 2. Get cash and total borrows
        cash = p_token_contract.functions.getCash().call()
        total_borrows = p_token_contract.functions.totalBorrows().call()
        
        print(f"   Cash (available liquidity): {cash:,} (raw)")
        print(f"   Total Borrows: {total_borrows:,} (raw)")
        
        # 3. Calculate total supply
        total_supply = cash + total_borrows
        total_supply_formatted = total_supply / (10 ** USDC_DECIMALS)
        
        print(f"   Total Supply: {total_supply:,} (raw)")
        print(f"   Total Supply: {total_supply_formatted:,.6f} USDC")
        print()
        
        # 4. Get price from oracle
        oracle_contract = w3.eth.contract(
            address=Web3.to_checksum_address(ORACLE_ADDRESS),
            abi=ORACLE_ABI
        )
        
        print(f"💰 Fetching price from Oracle: {ORACLE_ADDRESS}")
        price_raw = oracle_contract.functions.getUnderlyingPrice(
            Web3.to_checksum_address(BOOSTED_USDC_PTOKEN)
        ).call()
        
        price_usd = price_raw / 1e18
        
        print(f"   Price (raw): {price_raw:,}")
        print(f"   Price: ${price_usd:,.6f} USD")
        print()
        
        # 5. Calculate TVL
        tvl_usd = total_supply_formatted * price_usd
        
        print("=" * 60)
        print("📈 TVL Calculation:")
        print("=" * 60)
        print(f"   Formula: TVL = Total Supply × Price")
        print(f"   TVL = {total_supply_formatted:,.6f} USDC × ${price_usd:,.6f}")
        print(f"   TVL = ${tvl_usd:,.2f} USD")
        print("=" * 60)
        
        # Additional metrics
        cash_formatted = cash / (10 ** USDC_DECIMALS)
        borrows_formatted = total_borrows / (10 ** USDC_DECIMALS)
        borrows_value = borrows_formatted * price_usd
        
        print()
        print("📊 Additional Metrics:")
        print(f"   Available Liquidity: {cash_formatted:,.6f} USDC (${cash_formatted * price_usd:,.2f})")
        print(f"   Total Borrowed: {borrows_formatted:,.6f} USDC (${borrows_value:,.2f})")
        if total_supply_formatted > 0:
            utilization = (borrows_formatted / total_supply_formatted * 100)
            print(f"   Utilization: {utilization:.2f}%")
        else:
            print(f"   Utilization: 0.00%")
        
        return tvl_usd
        
    except Exception as e:
        print(f"❌ Error calculating TVL: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    calculate_boosted_usdc_tvl()

