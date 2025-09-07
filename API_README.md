# Multi-Agent Wealth Management API

A comprehensive REST API that exposes the AutoGen + Gemini AI wealth management system for automated financial analysis and planning.

## 🚀 Overview

This API provides access to a sophisticated multi-agent wealth management system that combines:
- **AutoGen Framework**: Multi-agent orchestration and coordination
- **Gemini AI**: Advanced financial calculations and insights
- **14 Specialized Agents**: Each handling specific aspects of financial analysis

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Client Apps   │    │   FastAPI Server │    │  Multi-Agent    │
│                 │◄──►│                  │◄──►│   System        │
│ - Web Apps      │    │ - REST Endpoints │    │ - AutoGen       │
│ - Mobile Apps   │    │ - File Upload    │    │ - Gemini AI     │
│ - Integrations  │    │ - Background     │    │ - 14 Agents     │
└─────────────────┘    │   Processing     │    └─────────────────┘
                       └──────────────────┘
```

## 🔧 Features

### Core API Endpoints
- **Health Check**: Monitor system status
- **File Upload**: Upload client financial data (CSV)
- **Analysis Management**: Start, monitor, and retrieve analysis results
- **Gemini AI Integration**: Direct access to AI-powered financial analysis
- **Batch Processing**: Multiple analysis types in parallel
- **Report Generation**: Download comprehensive analysis reports

### Multi-Agent Capabilities
1. **Ingestion & Validation**: Data quality and schema validation
2. **Entity Extraction**: Structured financial data extraction
3. **Financial Snapshot**: Net worth and position analysis
4. **Cash Flow Analysis**: Income/expense optimization
5. **Debt & Amortization**: Debt structure and payoff strategies
6. **Investments & Allocation**: Portfolio analysis and rebalancing
7. **Goals & Funding**: Goal-based financial planning
8. **Tax Analysis**: Tax optimization strategies
9. **Risk & Insurance**: Risk assessment and coverage analysis
10. **Compliance & Limits**: Regulatory compliance checks
11. **Recommendation Engine**: Personalized action plans
12. **Report Assembly**: Executive-level reporting
13. **Visualization**: Charts and dashboard generation
14. **Gemini AI Analysis**: AI-powered insights and calculations

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd Wealth_Managment_Autogen2

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 2. Environment Setup

Create a `.env` file with:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Start the API Server

```bash
python api_server.py
```

The server will start on `http://localhost:8000`

### 4. Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📚 API Endpoints

### Health & Status
- `GET /` - API information and endpoint list
- `GET /health` - System health check

### Data Management
- `POST /upload-data` - Upload client financial data (CSV)
- `GET /list-analyses` - List all completed analyses

### Analysis Management
- `POST /start-analysis` - Start comprehensive wealth management analysis
- `GET /analysis-status/{analysis_id}` - Check analysis progress
- `GET /analysis-results/{analysis_id}` - Get analysis results
- `GET /download-report/{analysis_id}` - Download analysis report

### Gemini AI Analysis
- `POST /gemini-analysis` - Perform specific AI-powered analysis
- `POST /batch-analysis` - Perform multiple analysis types

## 🔌 API Usage Examples

### Python Client

```python
from api_client_example import WealthManagementAPIClient

# Initialize client
client = WealthManagementAPIClient("http://localhost:8000")

# Check health
health = client.health_check()
print(f"API Status: {health['status']}")

# Start analysis
analysis = client.start_analysis(
    client_name="John Doe",
    analysis_types=["full"]
)

# Monitor progress
results = client.wait_for_analysis_completion(analysis['analysis_id'])
print(f"Analysis completed: {results['status']}")
```

### cURL Examples

```bash
# Health check
curl http://localhost:8000/health

# Start analysis
curl -X POST "http://localhost:8000/start-analysis" \
  -H "Content-Type: application/json" \
  -d '{"client_name": "John Doe", "analysis_types": ["full"]}'

# Check status
curl http://localhost:8000/analysis-status/{analysis_id}

# Get results
curl http://localhost:8000/analysis-results/{analysis_id}
```

### File Upload

```bash
# Upload CSV file
curl -X POST "http://localhost:8000/upload-data" \
  -F "file=@client_data.csv"
```

## 🤖 Gemini AI Integration

### Available Analysis Types

- **portfolio**: Investment portfolio analysis and optimization
- **tax**: Tax optimization strategies and savings
- **risk**: Risk assessment and insurance analysis
- **action_plan**: Comprehensive action planning
- **summary**: Executive-level financial summaries

### Custom Analysis

```python
# Custom financial analysis
result = client.perform_gemini_analysis(
    data=financial_data,
    analysis_type="custom_metric",
    custom_prompt="Analyze debt-to-income ratio and provide optimization strategies"
)
```

### Batch Analysis

```python
# Multiple analysis types
batch_result = client.perform_batch_analysis(
    data=financial_data,
    analysis_types=["portfolio", "tax", "risk", "action_plan"]
)
```

## 📊 Data Format

### Input Data Structure

The API accepts financial data in various formats:

```json
{
  "client_name": "John Doe",
  "age": 35,
  "income": 120000,
  "investments": 75000,
  "debt": 250000,
  "goals": ["retirement", "college_funding"],
  "accounts": {
    "checking": 15000,
    "savings": 25000,
    "401k": 50000
  }
}
```

### CSV Upload Format

Upload CSV files with columns like:
- Client information (name, age, income, etc.)
- Account balances
- Investment holdings
- Debt information
- Insurance policies
- Financial goals

## 🔄 Workflow

### Complete Analysis Pipeline

1. **Upload Data**: Client uploads financial data (CSV)
2. **Start Analysis**: API initiates multi-agent analysis
3. **Agent Execution**: 14 specialized agents process data
4. **Gemini AI Enhancement**: AI-powered insights and calculations
5. **Report Generation**: Comprehensive financial analysis report
6. **Result Delivery**: Client downloads or retrieves results

### Analysis Types

- **Full Analysis**: Complete 14-agent pipeline
- **Custom Analysis**: Specific agent combinations
- **Gemini AI**: Direct AI-powered analysis
- **Batch Processing**: Multiple analysis types

## 📈 Monitoring & Status

### Analysis Status Tracking

```json
{
  "status": "running",
  "progress": 65,
  "start_time": "2024-01-15T10:30:00Z",
  "client_name": "John Doe",
  "analysis_types": ["full"]
}
```

### Progress Monitoring

- Real-time progress updates
- Status tracking (running, completed, failed)
- Error handling and reporting
- Execution time monitoring

## 🛠️ Development

### Running Tests

```bash
# Test individual agents
python main.py --test

# Test API endpoints
python api_client_example.py
```

### Adding New Agents

1. Create agent class in `autogen_agents/`
2. Add configuration in `config.py`
3. Update orchestration in `orchestration_agent.py`
4. Add API endpoints if needed

### Customizing Gemini Prompts

Modify prompts in `gemini_client.py`:
```python
def _create_financial_prompt(self, task: str, data: Dict[str, Any], context: str = ""):
    # Customize prompt structure and instructions
    prompt = f"""
    Custom financial analysis prompt...
    """
    return prompt
```

## 🔒 Security & Configuration

### Environment Variables

- `GEMINI_API_KEY`: Google Gemini API key
- `API_HOST`: Server host (default: 0.0.0.0)
- `API_PORT`: Server port (default: 8000)

### CORS Configuration

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📱 Integration Examples

### Web Application

```javascript
// Start analysis
const response = await fetch('/api/start-analysis', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    client_name: 'John Doe',
    analysis_types: ['full']
  })
});

const analysis = await response.json();
console.log('Analysis ID:', analysis.analysis_id);
```

### Mobile App

```swift
// Swift example for iOS
let url = URL(string: "http://localhost:8000/start-analysis")!
var request = URLRequest(url: url)
request.httpMethod = "POST"
request.setValue("application/json", forHTTPHeaderField: "Content-Type")

let payload = [
    "client_name": "John Doe",
    "analysis_types": ["full"]
]
request.httpBody = try? JSONSerialization.data(withJSONObject: payload)

URLSession.shared.dataTask(with: request) { data, response, error in
    // Handle response
}.resume()
```

## 🚀 Deployment

### Production Setup

1. **Environment Configuration**
   ```bash
   export GEMINI_API_KEY=your_production_key
   export API_HOST=0.0.0.0
   export API_PORT=8000
   ```

2. **Process Management**
   ```bash
   # Using systemd
   sudo systemctl enable wealth-management-api
   sudo systemctl start wealth-management-api
   ```

3. **Reverse Proxy (Nginx)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📊 Performance & Scaling

### Optimization Tips

- Use background tasks for long-running analysis
- Implement caching for repeated requests
- Monitor memory usage with large datasets
- Use async processing for multiple clients

### Scaling Considerations

- Horizontal scaling with load balancers
- Database integration for persistent storage
- Message queues for analysis processing
- Microservices architecture for agent separation

## 🐛 Troubleshooting

### Common Issues

1. **Gemini API Key Error**
   - Verify `GEMINI_API_KEY` in `.env`
   - Check API key permissions and quotas

2. **Import Errors**
   - Ensure all dependencies are installed
   - Check Python path configuration

3. **Analysis Failures**
   - Review logs in `logs/` directory
   - Check data format and validation

4. **Performance Issues**
   - Monitor system resources
   - Optimize agent execution order
   - Implement caching strategies

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python api_server.py

# Check agent logs
tail -f logs/autogen_agents.log
```

## 📚 Additional Resources

- [AutoGen Framework Documentation](https://microsoft.github.io/autogen/)
- [Google Gemini API Documentation](https://ai.google.dev/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Wealth Management Best Practices](https://www.cfp.net/)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Implement changes
4. Add tests
5. Submit pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review API documentation at `/docs`
- Contact the development team

---

**Built with ❤️ using AutoGen + Gemini AI for intelligent wealth management**
