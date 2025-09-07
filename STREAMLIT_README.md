# 🚀 Streamlit Apps for Multi-Agent Wealth Management

## 📱 What You Have

✅ **Two Streamlit Applications** - Demo and Real-Time versions  
✅ **Uses Agent1_fixed (1).csv** - Your actual client data  
✅ **Real-Time Streaming** - Watch analysis happen live  
✅ **Gemini AI Integration** - Every calculation uses AI  
✅ **Beautiful UI** - Professional financial dashboard  

## 🎯 Two App Options

### 1. **Demo App** (`streamlit_app.py`)
- **Purpose**: Demonstrates the system with simulated results
- **Use Case**: Presentations, demos, testing UI
- **Data**: Uses your CSV but shows mock results
- **Speed**: Fast execution for demonstrations

### 2. **Real-Time App** (`streamlit_real_time.py`) ⭐ **RECOMMENDED**
- **Purpose**: Actual Gemini AI analysis with real results
- **Use Case**: Real client analysis, production use
- **Data**: Uses your CSV and calls Gemini API
- **Speed**: Real-time streaming as each agent completes

## 🚀 Quick Start

### Option 1: Use Startup Script (Recommended)
```bash
python start_system.py
```
Then select:
- **Option 2**: Real-Time Streamlit App
- **Option 3**: Demo Streamlit App

### Option 2: Direct Streamlit Commands
```bash
# Real-Time Analysis (Recommended)
streamlit run streamlit_real_time.py

# Demo Version
streamlit run streamlit_app.py
```

## 📊 What You'll See

### **Client Profile Section**
- Name, Age, Marital Status, Location
- Annual Income
- Data source verification

### **Real-Time Analysis Progress**
- 14-step progress bar
- Live status updates
- Step-by-step completion tracking
- Real-time Gemini API calls

### **Results Display**
- **🤖 AI Analysis**: Raw Gemini responses
- **📊 Financial Insights**: Interactive charts (Investment Allocation, Goal Progress, Net Worth, Cash Flow) + Key metrics
- **🎯 Recommendations**: Detailed step-by-step playbook with 23 actionable steps across 3 phases
- **📋 Executive Summary**: Comprehensive financial analysis document with detailed breakdown
- **📁 Export**: Download as JSON, Markdown, HTML (PDF), or Rich Text (DOC)

## 🔧 How It Works

### **Data Flow**
```
Agent1_fixed (1).csv → Streamlit → Gemini API → Real-Time Results
```

### **Analysis Steps**
1. **Ingestion & Validation** - Data quality check
2. **Entity Extraction** - Structured data extraction
3. **Financial Snapshot** - Net worth calculation
4. **Cash Flow Analysis** - Income/expense analysis
5. **Debt & Amortization** - Debt structure analysis
6. **Investments & Allocation** - Portfolio analysis
7. **Goals & Funding** - Financial goal planning
8. **Tax Analysis** - Tax optimization strategies
9. **Risk & Insurance** - Risk assessment
10. **Compliance & Limits** - Regulatory checks
11. **Recommendation Engine** - Strategic recommendations
12. **Report Assembly** - Executive summary
13. **Visualization** - Charts and graphs

## 🎯 Key Features

### **Real-Time Streaming**
- Watch each step complete live
- See Gemini API responses in real-time
- Progress tracking with visual indicators
- Immediate result display

### **Interactive Dashboard**
- Expandable result sections
- Tabbed interface for different views
- Downloadable reports
- Professional financial styling

### **Data Integration**
- Automatically loads your CSV file
- Extracts relevant financial data
- Sends structured prompts to Gemini
- Processes real client information

## 🔍 Sample Analysis Prompts

### **Financial Snapshot**
```
"Calculate net worth, debt-to-income ratio, and provide insights for a 33-year-old client with $145,000 annual income"
```

### **Portfolio Analysis**
```
"Analyze this investment portfolio for allocation, risk, and optimization opportunities. Client has moderate risk tolerance."
```

### **Tax Optimization**
```
"Create tax optimization strategies for a married couple filing jointly in California with $145,000 income and 401(k) matching."
```

## 🚨 Important Notes

### **API Key Required**
- Must have `GEMINI_API_KEY` in `.env` file
- Each analysis step uses Gemini API credits
- Real-time app makes actual API calls

### **Data Requirements**
- CSV file must be in project root
- File name: `Agent1_fixed (1).csv`
- Data structure must match expected format

### **Performance**
- Real-time app: ~2-3 seconds per step
- Demo app: Instant results
- Total analysis time: ~1-2 minutes

## 🔧 Troubleshooting

### **Streamlit Not Starting**
```bash
# Install Streamlit
pip install streamlit

# Check if it's in PATH
streamlit --version
```

### **CSV File Issues**
```bash
# Check file exists
ls -la "Agent1_fixed (1).csv"

# Check file permissions
chmod 644 "Agent1_fixed (1).csv"
```

### **Gemini API Errors**
```bash
# Check API key
cat .env | grep GEMINI_API_KEY

# Test API directly
python test_gemini_api.py
```

## 📱 Browser Access

Once started, Streamlit will automatically open:
- **Local**: http://localhost:8501
- **Network**: http://your-ip:8501

## 🎉 You're Ready!

**Start the real-time analysis:**
```bash
python start_system.py
# Select Option 2
```

**Watch your wealth management analysis happen live with real Gemini AI results!** 🚀

---

**Built with ❤️ using Streamlit + Gemini AI for real-time financial analysis**
