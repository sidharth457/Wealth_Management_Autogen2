"""
Test script for direct Gemini API integration
Tests the HTTP API calls to Gemini without using the google-generativeai library
"""

import os
import json
from dotenv import load_dotenv
from gemini_client import GeminiClient

# Load environment variables
load_dotenv()

def test_gemini_api():
    """Test the Gemini API client"""
    print("🧪 Testing Direct Gemini API Integration")
    print("=" * 50)
    
    try:
        # Initialize client
        client = GeminiClient()
        print("✅ Gemini client initialized successfully")
        
        # Test 1: Simple text generation
        print("\n📝 Test 1: Simple text generation")
        simple_prompt = "Explain how AI works in a few words"
        result = client._call_gemini_api(simple_prompt)
        
        if result["success"]:
            print(f"✅ Success: {result['text'][:100]}...")
        else:
            print(f"❌ Failed: {result['error']}")
        
        # Test 2: Financial metrics calculation
        print("\n💰 Test 2: Financial metrics calculation")
        sample_data = {
            "client_name": "Test Client",
            "age": 35,
            "income": 120000,
            "investments": 75000,
            "debt": 250000
        }
        
        result = client.calculate_financial_metrics(sample_data, ["debt_to_income_ratio", "savings_rate"])
        
        if result["success"]:
            print(f"✅ Financial metrics calculated: {result['text'][:100]}...")
        else:
            print(f"❌ Failed: {result['error']}")
        
        # Test 3: Portfolio analysis
        print("\n📊 Test 3: Portfolio analysis")
        portfolio_data = {
            "client_name": "Test Client",
            "investments": {
                "401k": 50000,
                "roth_ira": 25000,
                "taxable": 100000
            },
            "risk_tolerance": "moderate"
        }
        
        result = client.analyze_investment_portfolio(portfolio_data)
        
        if result["success"]:
            print(f"✅ Portfolio analysis completed: {result['text'][:100]}...")
        else:
            print(f"❌ Failed: {result['error']}")
        
        # Test 4: Tax optimization
        print("\n🏛️ Test 4: Tax optimization")
        tax_data = {
            "client_name": "Test Client",
            "income": 120000,
            "filing_status": "married_filing_jointly",
            "current_contributions": {
                "401k": 19500,
                "hsa": 3650
            }
        }
        
        result = client.generate_tax_optimization_plan(tax_data)
        
        if result["success"]:
            print(f"✅ Tax optimization plan generated: {result['text'][:100]}...")
        else:
            print(f"❌ Failed: {result['error']}")
        
        # Test 5: Risk assessment
        print("\n🛡️ Test 5: Risk assessment")
        risk_data = {
            "client_name": "Test Client",
            "age": 35,
            "dependents": 2,
            "income": 120000,
            "current_insurance": {
                "life": 500000,
                "disability": "employer_provided"
            }
        }
        
        result = client.create_risk_assessment(risk_data)
        
        if result["success"]:
            print(f"✅ Risk assessment completed: {result['text'][:100]}...")
        else:
            print(f"❌ Failed: {result['error']}")
        
        # Test 6: Batch analysis
        print("\n📦 Test 6: Batch analysis")
        batch_result = client.batch_process_analysis(
            sample_data, 
            ["portfolio", "tax", "risk"]
        )
        
        successful_analyses = sum(1 for r in batch_result.values() if r.get("success"))
        total_analyses = len(batch_result)
        
        print(f"✅ Batch analysis completed: {successful_analyses}/{total_analyses} successful")
        
        # Test 7: Action plan generation
        print("\n🎯 Test 7: Action plan generation")
        all_analysis = {
            "financial_snapshot": {"net_worth": 500000},
            "cash_flow": {"monthly_surplus": 2000},
            "debt_analysis": {"total_debt": 250000},
            "portfolio_analysis": {"allocation": "60% stocks, 40% bonds"}
        }
        
        result = client.generate_action_plan(all_analysis)
        
        if result["success"]:
            print(f"✅ Action plan generated: {result['text'][:100]}...")
        else:
            print(f"❌ Failed: {result['error']}")
        
        print("\n🎉 All tests completed!")
        
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        print("Make sure GEMINI_API_KEY is set in your .env file")

def test_curl_equivalent():
    """Test the equivalent of the curl command you provided"""
    print("\n🔧 Testing cURL Equivalent")
    print("=" * 30)
    
    try:
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            print("❌ GEMINI_API_KEY not found in environment")
            return
        
        import requests
        
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        headers = {
            'Content-Type': 'application/json',
            'X-goog-api-key': api_key
        }
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": "Explain how AI works in a few words"
                        }
                    ]
                }
            ]
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        if 'candidates' in result and len(result['candidates']) > 0:
            generated_text = result['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ cURL equivalent successful: {generated_text}")
        else:
            print(f"❌ No response generated: {result}")
            
    except Exception as e:
        print(f"❌ cURL equivalent test failed: {str(e)}")

if __name__ == "__main__":
    print("Direct Gemini API Integration Test")
    print("=" * 50)
    
    # Check if API key is available
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment variables")
        print("Please create a .env file with your Gemini API key:")
        print("GEMINI_API_KEY=your_api_key_here")
        exit(1)
    
    print(f"✅ API Key found: {api_key[:10]}...")
    
    # Run tests
    test_gemini_api()
    test_curl_equivalent()
    
    print("\n" + "=" * 50)
    print("Test completed! Check the results above.")
