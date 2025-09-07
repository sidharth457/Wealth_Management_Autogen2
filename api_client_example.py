"""
API Client Example for Multi-Agent Wealth Management System
Demonstrates how to use all API endpoints for wealth management analysis
"""

import requests
import json
import time
import os
from typing import Dict, Any, List

class WealthManagementAPIClient:
    """Client for interacting with the Wealth Management API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health status"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def upload_data(self, csv_file_path: str) -> Dict[str, Any]:
        """Upload client financial data"""
        if not os.path.exists(csv_file_path):
            raise FileNotFoundError(f"CSV file not found: {csv_file_path}")
        
        with open(csv_file_path, 'rb') as f:
            files = {'file': (os.path.basename(csv_file_path), f, 'text/csv')}
            response = self.session.post(f"{self.base_url}/upload-data", files=files)
            response.raise_for_status()
            return response.json()
    
    def start_analysis(self, client_name: str, analysis_types: List[str] = ["full"]) -> Dict[str, Any]:
        """Start a comprehensive wealth management analysis"""
        payload = {
            "client_name": client_name,
            "analysis_types": analysis_types,
            "priority": "normal"
        }
        
        response = self.session.post(f"{self.base_url}/start-analysis", json=payload)
        response.raise_for_status()
        return response.json()
    
    def get_analysis_status(self, analysis_id: str) -> Dict[str, Any]:
        """Get the current status of an analysis"""
        response = self.session.get(f"{self.base_url}/analysis-status/{analysis_id}")
        response.raise_for_status()
        return response.json()
    
    def get_analysis_results(self, analysis_id: str) -> Dict[str, Any]:
        """Get the complete results of an analysis"""
        response = self.session.get(f"{self.base_url}/analysis-results/{analysis_id}")
        response.raise_for_status()
        return response.json()
    
    def perform_gemini_analysis(self, data: Dict[str, Any], analysis_type: str, 
                               custom_prompt: str = None) -> Dict[str, Any]:
        """Perform specific analysis using Gemini AI"""
        payload = {
            "data": data,
            "analysis_type": analysis_type
        }
        
        if custom_prompt:
            payload["custom_prompt"] = custom_prompt
        
        response = self.session.post(f"{self.base_url}/gemini-analysis", json=payload)
        response.raise_for_status()
        return response.json()
    
    def perform_batch_analysis(self, data: Dict[str, Any], analysis_types: List[str]) -> Dict[str, Any]:
        """Perform multiple types of analysis using Gemini AI"""
        payload = {
            "data": data,
            "analysis_types": analysis_types
        }
        
        response = self.session.post(f"{self.base_url}/batch-analysis", json=payload)
        response.raise_for_status()
        return response.json()
    
    def download_report(self, analysis_id: str, output_path: str = None) -> str:
        """Download the complete analysis report"""
        if output_path is None:
            output_path = f"report_{analysis_id}.json"
        
        response = self.session.get(f"{self.base_url}/download-report/{analysis_id}")
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        return output_path
    
    def list_analyses(self) -> Dict[str, Any]:
        """List all completed analyses"""
        response = self.session.get(f"{self.base_url}/list-analyses")
        response.raise_for_status()
        return response.json()
    
    def wait_for_analysis_completion(self, analysis_id: str, timeout_minutes: int = 15, 
                                   check_interval: int = 30) -> Dict[str, Any]:
        """Wait for analysis to complete and return results"""
        start_time = time.time()
        timeout_seconds = timeout_minutes * 60
        
        print(f"Waiting for analysis {analysis_id} to complete...")
        
        while time.time() - start_time < timeout_seconds:
            status = self.get_analysis_status(analysis_id)
            
            if status["status"] == "completed":
                print(f"Analysis completed! Progress: {status.get('progress', 0)}%")
                return self.get_analysis_results(analysis_id)
            elif status["status"] == "failed":
                error_msg = status.get("error", "Unknown error")
                raise Exception(f"Analysis failed: {error_msg}")
            
            progress = status.get("progress", 0)
            print(f"Progress: {progress}% - Status: {status['status']}")
            
            time.sleep(check_interval)
        
        raise TimeoutError(f"Analysis did not complete within {timeout_minutes} minutes")

def demonstrate_full_workflow():
    """Demonstrate the complete workflow using the API"""
    
    print("🚀 Multi-Agent Wealth Management API Demo")
    print("=" * 50)
    
    # Initialize client
    client = WealthManagementAPIClient()
    
    try:
        # 1. Health Check
        print("\n1. Checking API Health...")
        health = client.health_check()
        print(f"✅ API Status: {health['status']}")
        print(f"   Gemini: {health['services']['gemini']}")
        print(f"   AutoGen: {health['services']['autogen']}")
        
        # 2. Upload Data (if CSV file exists)
        csv_file = "Agent1_fixed (1).csv"
        if os.path.exists(csv_file):
            print(f"\n2. Uploading data file: {csv_file}")
            upload_result = client.upload_data(csv_file)
            print(f"✅ File uploaded: {upload_result['file_id']}")
        else:
            print(f"\n2. Skipping file upload (file not found: {csv_file})")
        
        # 3. Start Analysis
        print("\n3. Starting Wealth Management Analysis...")
        analysis_request = client.start_analysis(
            client_name="Alex Parker Family",
            analysis_types=["full"]
        )
        analysis_id = analysis_request["analysis_id"]
        print(f"✅ Analysis started: {analysis_id}")
        print(f"   Estimated completion: {analysis_request['estimated_completion']}")
        
        # 4. Monitor Progress
        print("\n4. Monitoring Analysis Progress...")
        try:
            results = client.wait_for_analysis_completion(analysis_id, timeout_minutes=10)
            print(f"✅ Analysis completed successfully!")
            print(f"   Execution time: {results['execution_time']}")
            print(f"   Results keys: {list(results['results'].keys())}")
        except TimeoutError:
            print("⏰ Analysis is still running (timeout reached)")
            print("   You can check status manually using the analysis ID")
        
        # 5. Demonstrate Gemini Analysis
        print("\n5. Demonstrating Gemini AI Analysis...")
        
        # Sample financial data
        sample_data = {
            "client_name": "Sample Client",
            "age": 35,
            "income": 120000,
            "investments": 75000,
            "debt": 250000,
            "goals": ["retirement", "college_funding", "emergency_fund"]
        }
        
        # Portfolio analysis
        print("   - Portfolio Analysis...")
        portfolio_result = client.perform_gemini_analysis(sample_data, "portfolio")
        print(f"     ✅ Portfolio analysis completed")
        
        # Tax optimization
        print("   - Tax Optimization...")
        tax_result = client.perform_gemini_analysis(sample_data, "tax")
        print(f"     ✅ Tax optimization completed")
        
        # Risk assessment
        print("   - Risk Assessment...")
        risk_result = client.perform_gemini_analysis(sample_data, "risk")
        print(f"     ✅ Risk assessment completed")
        
        # 6. Batch Analysis
        print("\n6. Performing Batch Analysis...")
        batch_result = client.perform_batch_analysis(
            sample_data, 
            ["portfolio", "tax", "risk", "action_plan"]
        )
        print(f"✅ Batch analysis completed for {len(batch_result['analysis_types'])} types")
        
        # 7. List All Analyses
        print("\n7. Listing All Analyses...")
        analyses = client.list_analyses()
        print(f"✅ Total analyses: {analyses['total_analyses']}")
        for analysis in analyses['analyses']:
            print(f"   - {analysis['analysis_id']}: {analysis['client_name']} ({analysis['status']})")
        
        # 8. Download Report (if analysis completed)
        if 'results' in locals():
            print("\n8. Downloading Analysis Report...")
            try:
                report_path = client.download_report(analysis_id)
                print(f"✅ Report downloaded to: {report_path}")
            except Exception as e:
                print(f"⚠️  Could not download report: {e}")
        
        print("\n🎉 Demo completed successfully!")
        print(f"📊 Analysis ID for reference: {analysis_id}")
        print(f"🌐 API Documentation: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"\n❌ Error during demo: {str(e)}")
        print("   Make sure the API server is running on http://localhost:8000")

def demonstrate_individual_endpoints():
    """Demonstrate individual API endpoints"""
    
    print("\n🔧 Individual Endpoint Examples")
    print("=" * 40)
    
    client = WealthManagementAPIClient()
    
    # Health Check
    print("\n📊 Health Check:")
    try:
        health = client.health_check()
        print(f"   Status: {health['status']}")
        print(f"   Services: {json.dumps(health['services'], indent=6)}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Gemini Analysis Examples
    print("\n🤖 Gemini AI Analysis Examples:")
    
    sample_data = {
        "client_name": "Test Client",
        "age": 40,
        "income": 150000,
        "investments": 100000,
        "debt": 300000
    }
    
    analysis_types = ["portfolio", "tax", "risk", "action_plan"]
    
    for analysis_type in analysis_types:
        try:
            print(f"   - {analysis_type.title()} Analysis...")
            result = client.perform_gemini_analysis(sample_data, analysis_type)
            print(f"     ✅ Success: {result['success']}")
        except Exception as e:
            print(f"     ❌ Error: {e}")
    
    # Batch Analysis
    print("\n📦 Batch Analysis:")
    try:
        batch_result = client.perform_batch_analysis(sample_data, analysis_types)
        print(f"   ✅ Batch analysis completed")
        print(f"   📊 Results for: {', '.join(batch_result['analysis_types'])}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    print("Multi-Agent Wealth Management API Client Examples")
    print("=" * 60)
    
    # Check if API server is running
    try:
        client = WealthManagementAPIClient()
        client.health_check()
        print("✅ API server is running")
        
        # Run demonstrations
        demonstrate_full_workflow()
        demonstrate_individual_endpoints()
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server")
        print("   Make sure to start the server first:")
        print("   python api_server.py")
        print("\n   Then run this client example")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("   Check if the API server is running and accessible")
