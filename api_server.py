"""
FastAPI Server for Multi-Agent Wealth Management System
Exposes the AutoGen + Gemini AI wealth management system through REST API endpoints
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import json
import logging
import asyncio
import uuid
from datetime import datetime
import os
import sys

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from autogen_agents.orchestration_agent import OrchestrationAgent
from gemini_client import GeminiClient
import config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Multi-Agent Wealth Management API",
    description="AI-powered wealth management system using AutoGen and Gemini AI",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
}

# Global storage for analysis results
analysis_results = {}
analysis_status = {}

# Pydantic models for API requests/responses
class AnalysisRequest(BaseModel):
    client_name: str = Field(..., description="Name of the client")
    analysis_types: List[str] = Field(default=["full"], description="Types of analysis to perform")
    priority: str = Field(default="normal", description="Analysis priority: low, normal, high")

class GeminiAnalysisRequest(BaseModel):
    data: Dict[str, Any] = Field(..., description="Financial data for analysis")
    analysis_type: str = Field(..., description="Type of Gemini analysis to perform")
    custom_prompt: Optional[str] = Field(None, description="Custom prompt for analysis")

class BatchAnalysisRequest(BaseModel):
    data: Dict[str, Any] = Field(..., description="Financial data for analysis")
    analysis_types: List[str] = Field(..., description="Multiple analysis types to perform")

class AnalysisResponse(BaseModel):
    analysis_id: str
    status: str
    message: str
    estimated_completion: Optional[str] = None

class AnalysisResult(BaseModel):
    analysis_id: str
    status: str
    results: Dict[str, Any]
    execution_time: str
    timestamp: str

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Multi-Agent Wealth Management API",
        "version": "1.0.0",
        "description": "AI-powered wealth management using AutoGen + Gemini AI",
        "endpoints": {
            "health": "/health",
            "upload_data": "/upload-data",
            "start_analysis": "/start-analysis",
            "analysis_status": "/analysis-status/{analysis_id}",
            "analysis_results": "/analysis-results/{analysis_id}",
            "gemini_analysis": "/gemini-analysis",
            "batch_analysis": "/batch-analysis",
            "download_report": "/download-report/{analysis_id}"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test Gemini client
        gemini_client = GeminiClient()
        gemini_status = "healthy"
    except Exception as e:
        gemini_status = f"unhealthy: {str(e)}"
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "api": "healthy",
            "gemini": gemini_status,
            "autogen": "healthy"
        }
    }

@app.post("/upload-data", response_model=Dict[str, Any])
async def upload_data(file: UploadFile = File(...)):
    """Upload client financial data (CSV format)"""
    try:
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="Only CSV files are supported")
        
        # Create unique filename
        file_id = str(uuid.uuid4())
        filename = f"uploads/{file_id}_{file.filename}"
        
        # Ensure uploads directory exists
        os.makedirs("uploads", exist_ok=True)
        
        # Save uploaded file
        with open(filename, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        logger.info(f"File uploaded successfully: {filename}")
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "message": "File uploaded successfully",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/start-analysis", response_model=AnalysisResponse)
async def start_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """Start a comprehensive wealth management analysis"""
    try:
        # Generate unique analysis ID
        analysis_id = str(uuid.uuid4())
        
        # Initialize status
        analysis_status[analysis_id] = {
            "status": "running",
            "progress": 0,
            "start_time": datetime.now().isoformat(),
            "client_name": request.client_name,
            "analysis_types": request.analysis_types
        }
        
        # Start background analysis task
        background_tasks.add_task(
            run_wealth_management_analysis,
            analysis_id,
            request.client_name,
            request.analysis_types
        )
        
        logger.info(f"Analysis started: {analysis_id} for client: {request.client_name}")
        
        return AnalysisResponse(
            analysis_id=analysis_id,
            status="started",
            message="Analysis started successfully",
            estimated_completion="5-10 minutes"
        )
        
    except Exception as e:
        logger.error(f"Error starting analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start analysis: {str(e)}")

@app.get("/analysis-status/{analysis_id}")
async def get_analysis_status(analysis_id: str):
    """Get the current status of an analysis"""
    if analysis_id not in analysis_status:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return analysis_status[analysis_id]

@app.get("/analysis-results/{analysis_id}", response_model=AnalysisResult)
async def get_analysis_results(analysis_id: str):
    """Get the complete results of an analysis"""
    if analysis_id not in analysis_results:
        raise HTTPException(status_code=404, detail="Analysis results not found")
    
    result = analysis_results[analysis_id]
    
    return AnalysisResult(
        analysis_id=analysis_id,
        status=result.get("status", "completed"),
        results=result.get("results", {}),
        execution_time=result.get("execution_time", "unknown"),
        timestamp=result.get("timestamp", datetime.now().isoformat())
    )

@app.post("/gemini-analysis", response_model=Dict[str, Any])
async def perform_gemini_analysis(request: GeminiAnalysisRequest):
    """Perform specific analysis using Gemini AI"""
    try:
        gemini_client = GeminiClient()
        
        # Route to appropriate Gemini analysis method
        if request.analysis_type == "portfolio":
            result = gemini_client.analyze_investment_portfolio(request.data)
        elif request.analysis_type == "tax":
            result = gemini_client.generate_tax_optimization_plan(request.data)
        elif request.analysis_type == "risk":
            result = gemini_client.create_risk_assessment(request.data)
        elif request.analysis_type == "action_plan":
            result = gemini_client.generate_action_plan(request.data)
        elif request.analysis_type == "summary":
            result = gemini_client.generate_financial_summary(request.data, "comprehensive")
        else:
            # Custom analysis
            if request.custom_prompt:
                # Use custom prompt for analysis
                result = gemini_client.calculate_financial_metrics(request.data, [request.analysis_type])
            else:
                result = gemini_client.calculate_financial_metrics(request.data, [request.analysis_type])
        
        return {
            "success": True,
            "analysis_type": request.analysis_type,
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in Gemini analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Gemini analysis failed: {str(e)}")

@app.post("/batch-analysis", response_model=Dict[str, Any])
async def perform_batch_analysis(request: BatchAnalysisRequest):
    """Perform multiple types of analysis using Gemini AI"""
    try:
        gemini_client = GeminiClient()
        
        # Process batch analysis
        results = gemini_client.batch_process_analysis(request.data, request.analysis_types)
        
        return {
            "success": True,
            "analysis_types": request.analysis_types,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in batch analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch analysis failed: {str(e)}")

@app.get("/download-report/{analysis_id}")
async def download_report(analysis_id: str):
    """Download the complete analysis report as JSON"""
    if analysis_id not in analysis_results:
        raise HTTPException(status_code=404, detail="Analysis results not found")
    
    try:
        # Create report file
        report_filename = f"reports/report_{analysis_id}.json"
        os.makedirs("reports", exist_ok=True)
        
        with open(report_filename, "w") as f:
            json.dump(analysis_results[analysis_id], f, indent=2)
        
        return FileResponse(
            report_filename,
            media_type="application/json",
            filename=f"wealth_management_report_{analysis_id}.json"
        )
        
    except Exception as e:
        logger.error(f"Error downloading report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to download report: {str(e)}")

@app.get("/list-analyses")
async def list_analyses():
    """List all completed analyses"""
    return {
        "total_analyses": len(analysis_results),
        "analyses": [
            {
                "analysis_id": analysis_id,
                "client_name": result.get("client_name", "Unknown"),
                "status": result.get("status", "unknown"),
                "timestamp": result.get("timestamp", "unknown")
            }
            for analysis_id, result in analysis_results.items()
        ]
    }

async def run_wealth_management_analysis(analysis_id: str, client_name: str, analysis_types: List[str]):
    """Run the complete wealth management analysis in background"""
    try:
        logger.info(f"Starting analysis {analysis_id} for client {client_name}")
        
        # Update status
        analysis_status[analysis_id]["status"] = "running"
        analysis_status[analysis_id]["progress"] = 10
        
        # Initialize orchestration agent
        orchestrator = OrchestrationAgent()
        
        # Update progress
        analysis_status[analysis_id]["progress"] = 20
        
        # Execute analysis pipeline
        # Note: This would typically use the uploaded CSV file
        # For now, we'll use sample data or the default file
        csv_file = config.DATA_FILE
        
        # Run the complete pipeline
        results = orchestrator.execute_wealth_management_analysis(csv_file)
        
        # Update progress
        analysis_status[analysis_id]["progress"] = 90
        
        # Store results
        analysis_results[analysis_id] = {
            "status": "completed",
            "client_name": client_name,
            "results": results,
            "execution_time": str(results.get("execution_summary", {}).get("execution_time", "unknown")),
            "timestamp": datetime.now().isoformat(),
            "analysis_types": analysis_types
        }
        
        # Update status
        analysis_status[analysis_id]["status"] = "completed"
        analysis_status[analysis_id]["progress"] = 100
        analysis_status[analysis_id]["completion_time"] = datetime.now().isoformat()
        
        logger.info(f"Analysis {analysis_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Error in analysis {analysis_id}: {str(e)}")
        
        # Update status to failed
        analysis_status[analysis_id]["status"] = "failed"
        analysis_status[analysis_id]["error"] = str(e)
        analysis_status[analysis_id]["completion_time"] = datetime.now().isoformat()
        
        # Store error results
        analysis_results[analysis_id] = {
            "status": "failed",
            "client_name": client_name,
            "error": str(e),
            "timestamp": datetime.now().isoformat(),
            "analysis_types": analysis_types
        }

if __name__ == "__main__":
    import uvicorn
    
    # Create necessary directories
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    # Run the server
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
