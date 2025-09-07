"""
Startup script for the Multi-Agent Wealth Management System
Provides easy access to start the API server or run tests
"""

import os
import sys
import subprocess
from pathlib import Path

def check_environment():
    """Check if environment is properly set up"""
    print("🔍 Checking Environment Setup...")
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found!")
        print("Creating .env file with template...")
        
        env_content = """# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# API Server Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Logging
LOG_LEVEL=INFO
"""
        
        with open(".env", "w") as f:
            f.write(env_content)
        
        print("✅ .env file created!")
        print("⚠️  Please edit .env and add your actual GEMINI_API_KEY")
        return False
    
    # Check if GEMINI_API_KEY is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key or api_key == "your_gemini_api_key_here":
        print("❌ GEMINI_API_KEY not set in .env file!")
        print("Please edit .env and add your actual Gemini API key")
        return False
    
    print(f"✅ GEMINI_API_KEY found: {api_key[:10]}...")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing Dependencies...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print(f"Error output: {e.stderr}")
        return False

def start_api_server():
    """Start the FastAPI server"""
    print("\n🚀 Starting API Server...")
    
    try:
        # Create necessary directories
        os.makedirs("uploads", exist_ok=True)
        os.makedirs("reports", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        
        print("✅ Directories created")
        print("🌐 Starting server on http://localhost:8000")
        print("📚 API Documentation: http://localhost:8000/docs")
        print("⏹️  Press Ctrl+C to stop the server")
        
        # Start the server
        subprocess.run([sys.executable, "api_server.py"])
        
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user")
    except Exception as e:
        print(f"❌ Failed to start server: {e}")

def start_streamlit_real_time():
    """Start the real-time Streamlit app"""
    print("\n🚀 Starting Real-Time Streamlit App...")
    
    try:
        print("✅ Starting Streamlit with real-time Gemini analysis")
        print("🌐 App will open in your browser")
        print("📊 Uses Agent1_fixed (1).csv for real analysis")
        print("⏹️  Press Ctrl+C to stop the app")
        
        # Start Streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_real_time.py"])
        
    except KeyboardInterrupt:
        print("\n⏹️  Streamlit app stopped by user")
    except Exception as e:
        print(f"❌ Failed to start Streamlit app: {e}")

def start_streamlit_demo():
    """Start the demo Streamlit app"""
    print("\n🚀 Starting Demo Streamlit App...")
    
    try:
        print("✅ Starting Streamlit with demo analysis")
        print("🌐 App will open in your browser")
        print("📊 Uses Agent1_fixed (1).csv for demo")
        print("⏹️  Press Ctrl+C to stop the app")
        
        # Start Streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])
        
    except KeyboardInterrupt:
        print("\n⏹️  Streamlit app stopped by user")
    except Exception as e:
        print(f"❌ Failed to start Streamlit app: {e}")

def run_tests():
    """Run the Gemini API tests"""
    print("\n🧪 Running Gemini API Tests...")
    
    try:
        subprocess.run([sys.executable, "test_gemini_api.py"], check=True)
        print("✅ Tests completed!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Tests failed: {e}")

def run_client_example():
    """Run the API client example"""
    print("\n🔌 Running API Client Example...")
    
    try:
        subprocess.run([sys.executable, "api_client_example.py"], check=True)
        print("✅ Client example completed!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Client example failed: {e}")

def show_menu():
    """Show the main menu"""
    print("\n" + "=" * 60)
    print("🚀 Multi-Agent Wealth Management System")
    print("=" * 60)
    print("1. Start API Server")
    print("2. Start Streamlit App (Real-Time)")
    print("3. Start Streamlit App (Demo)")
    print("4. Run Gemini API Tests")
    print("5. Run API Client Example")
    print("6. Install Dependencies")
    print("7. Check Environment")
    print("8. Exit")
    print("=" * 60)

def main():
    """Main function"""
    print("Welcome to the Multi-Agent Wealth Management System!")
    
    # Check environment first
    if not check_environment():
        print("\n⚠️  Environment not properly configured.")
        print("Please set up your .env file and try again.")
        return
    
    while True:
        show_menu()
        
        try:
            choice = input("\nSelect an option (1-8): ").strip()
            
            if choice == "1":
                start_api_server()
            elif choice == "2":
                start_streamlit_real_time()
            elif choice == "3":
                start_streamlit_demo()
            elif choice == "4":
                run_tests()
            elif choice == "5":
                run_client_example()
            elif choice == "6":
                install_dependencies()
            elif choice == "7":
                check_environment()
            elif choice == "8":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please select 1-8.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
