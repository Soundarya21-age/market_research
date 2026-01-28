"""
REST API for Market Research Framework
FastAPI endpoints for /analyze and /chat
"""

import json
import logging
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import uuid

# Import our agents
from agents.orchestrator import AgentOrchestrator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('execution_logs.txt'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Market Research Framework API", version="1.0.0")

# Initialize orchestrator
orchestrator = AgentOrchestrator()

# Store generated reports (in-memory for this assignment)
reports_store = {}


# Request/Response Models
class AnalyzeRequest(BaseModel):
    industry: str
    from_date: str
    to_date: str
    focus: Optional[str] = "regulatory"


class AnalyzeResponse(BaseModel):
    report_id: str
    status: str
    message: str


class ChatRequest(BaseModel):
    report_id: str
    question: str


class ChatResponse(BaseModel):
    answer: str
    citations: list


# Endpoints
@app.post("/analyze")
async def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    """
    Triggers the full research pipeline
    Returns report_id and JSON report
    """
    try:
        logger.info(f"[API] POST /analyze - Industry: {request.industry}, "
                   f"From: {request.from_date}, To: {request.to_date}, Focus: {request.focus}")
        
        # Validate dates
        try:
            datetime.strptime(request.from_date, "%Y-%m-%d")
            datetime.strptime(request.to_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
        
        # Generate report_id
        report_id = str(uuid.uuid4())[:8]
        
        # Execute pipeline
        logger.info(f"[API] Executing pipeline for report_id: {report_id}")
        report = orchestrator.execute_pipeline(
            industry=request.industry,
            from_date=request.from_date,
            to_date=request.to_date,
            focus=request.focus
        )
        
        # Store report
        reports_store[report_id] = {
            "report": report,
            "timestamp": datetime.now().isoformat(),
            "request": request.dict()
        }
        
        # Save report to file
        with open(f"report_{report_id}.json", "w") as f:
            json.dump(report, f, indent=2)
        logger.info(f"[API] Report saved to report_{report_id}.json")
        
        return AnalyzeResponse(
            report_id=report_id,
            status="success",
            message=f"Market intelligence report generated. ID: {report_id}"
        )
    
    except Exception as e:
        logger.error(f"[API] Error in /analyze: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")


@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Q&A endpoint on generated reports
    Only answers based on the generated report context
    """
    try:
        logger.info(f"[API] POST /chat - Report ID: {request.report_id}, Question: {request.question}")
        
        # Retrieve report
        if request.report_id not in reports_store:
            raise HTTPException(status_code=404, detail=f"Report {request.report_id} not found")
        
        report_data = reports_store[request.report_id]["report"]
        
        # Simulate intelligent Q&A (in production, would use LLM with RAG)
        answer = f"Based on the generated market intelligence report for {request.report_id}: "
        
        # Simple keyword matching for different question types
        question_lower = request.question.lower()
        
        if "risk" in question_lower or "regulatory" in question_lower:
            risks = report_data.get("risks", [])
            answer += f"The top risks identified are: {', '.join(risks[:3] if risks else ['N/A'])}. "
        elif "opportunity" in question_lower or "opp" in question_lower:
            opps = report_data.get("opportunities", [])
            answer += f"Key opportunities include: {', '.join(opps[:3] if opps else ['N/A'])}. "
        elif "competitor" in question_lower or "comp" in question_lower:
            competitors = report_data.get("competitors", [])
            answer += f"Competitors identified: {', '.join(competitors[:3] if competitors else ['N/A'])}. "
        elif "action" in question_lower or "90" in question_lower:
            plan = report_data.get("90_day_plan", {})
            actions = plan.get("0_30", [])
            answer += f"Immediate actions (0-30 days): {', '.join(actions if actions else ['N/A'])}. "
        else:
            summary = report_data.get("summary", "")
            answer += summary[:200] if summary else "Unable to answer based on report context."
        
        # Get citations from impact_radar
        citations = []
        for item in report_data.get("impact_radar", [])[:3]:
            if "url" in item:
                citations.append(item["url"])
        
        logger.info(f"[API] Chat response generated with {len(citations)} citations")
        
        return ChatResponse(
            answer=answer,
            citations=citations
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[API] Error in /chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")


@app.get("/health")
async def health() -> dict:
    """
    Health check endpoint
    Returns 200 OK if server is healthy
    """
    logger.info("[API] GET /health - Server is healthy")
    return {"status": "ok", "message": "Market Research Framework API is running"}


@app.get("/report/{report_id}")
async def get_report(report_id: str) -> dict:
    """
    Retrieve a previously generated report
    """
    try:
        if report_id not in reports_store:
            raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
        
        logger.info(f"[API] GET /report/{report_id} - Retrieving report")
        return reports_store[report_id]["report"]
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[API] Error retrieving report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving report: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting FastAPI server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
