# 🚀 Quick Start Guide - Multi-Agent Wealth Management System

## What You Have Now

✅ **Complete API-based system** - All agents work through HTTP API calls  
✅ **Direct Gemini integration** - Uses your API key directly via HTTP calls  
✅ **No external libraries** - Pure Python with requests library  
✅ **14 specialized agents** - Each using Gemini AI for analysis  
✅ **FastAPI server** - RESTful API endpoints for everything  

## 🎯 Key Change: All Agents Now Use Gemini AI

**Before**: Agents used rule-based logic and calculations  
**Now**: All agents make API calls to Gemini for:
- Financial calculations
- Risk assessments  
- Portfolio analysis
- Tax optimization
- Action planning
- Executive summaries

## 🚀 Get Started in 3 Steps

### Step 1: Set Up Your API Key

Create a `.env` file in your project root:
```env
GEMINI_API_KEY=AIzaSyC_dNmXkPhgnehw-MHq386TCLdpZ7_Z8fU
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Start the System

```bash
python start_system.py
```

Then select option 1 to start the API server!

## 🔧 How It Works Now

### 1. **Agent Execution Flow**
```
Client Request → API Server → AutoGen Orchestration → Gemini API Calls → Results
```

### 2. **Example: Financial Snapshot Agent**
- **Before**: Calculated net worth using formulas
- **Now**: Sends data to Gemini with prompt: *"Calculate net worth, assets, liabilities, and provide insights"*

### 3. **Example: Portfolio Analysis Agent**  
- **Before**: Used predefined allocation rules
- **Now**: Sends portfolio data to Gemini with prompt: *"Analyze this portfolio for allocation, risk, and optimization opportunities"*

## 🌐 API Endpoints

Once running, access:
- **API Server**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 🧪 Test the System

### Test Gemini Integration
```bash
python test_gemini_api.py
```

### Test Full API
```bash
python api_client_example.py
```

## 📊 What Each Agent Does with Gemini

| Agent | Gemini Prompt | Output |
|-------|---------------|---------|
| **Financial Snapshot** | "Calculate net worth, assets, liabilities" | AI-generated financial position |
| **Cash Flow** | "Analyze income vs expenses, optimize cash flow" | AI-generated cash flow insights |
| **Portfolio** | "Analyze portfolio allocation and risk" | AI-generated portfolio recommendations |
| **Tax** | "Create tax optimization strategies" | AI-generated tax savings plan |
| **Risk** | "Assess financial risks and insurance needs" | AI-generated risk assessment |
| **Goals** | "Create funding strategies for financial goals" | AI-generated goal planning |
| **Recommendations** | "Synthesize all analysis into action plan" | AI-generated strategic plan |

## 🔌 Making API Calls

### Start Analysis
```bash
curl -X POST "http://localhost:8000/start-analysis" \
  -H "Content-Type: application/json" \
  -d '{"client_name": "John Doe", "analysis_types": ["full"]}'
```

### Direct Gemini Analysis
```bash
curl -X POST "http://localhost:8000/gemini-analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "data": {"income": 100000, "debt": 200000},
    "analysis_type": "portfolio"
  }'
```

## 🎯 Key Benefits

1. **AI-Powered**: Every calculation and insight comes from Gemini
2. **No Rules**: No hardcoded financial formulas
3. **Adaptive**: Gemini adapts to different client situations
4. **Comprehensive**: AI considers context and relationships
5. **Scalable**: Easy to add new analysis types

## 🚨 Important Notes

- **API Key**: Keep your Gemini API key secure
- **Rate Limits**: Be aware of Gemini API usage limits
- **Costs**: Each agent call uses Gemini API credits
- **Quality**: Results depend on prompt engineering

## 🔍 Troubleshooting

### API Key Issues
```bash
# Check if key is loaded
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(os.getenv('GEMINI_API_KEY'))"
```

### Test Gemini Directly
```bash
curl "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent" \
  -H 'Content-Type: application/json' \
  -H 'X-goog-api-key: YOUR_API_KEY' \
  -X POST \
  -d '{"contents":[{"parts":[{"text":"Hello Gemini!"}]}]}'
```

## 🎉 You're Ready!

Your multi-agent wealth management system now:
- ✅ Uses Gemini AI for ALL calculations
- ✅ Works through REST API calls
- ✅ Has no hardcoded financial rules
- ✅ Provides AI-powered insights
- ✅ Is fully scalable and extensible

**Start the system**: `python start_system.py`  
**Access API**: http://localhost:8000/docs  
**Test everything**: Run the test scripts!

---

**Built with ❤️ using AutoGen + Gemini AI for intelligent wealth management**
