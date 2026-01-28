"""
Test script to generate sample report and execution logs
Run this to demonstrate the system working
"""

import sys
import json
import logging
from datetime import datetime

# Setup logging to both file and console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('execution_logs.txt', mode='w'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Import orchestrator
from agents.orchestrator import AgentOrchestrator


def main():
    """
    Generate a sample market intelligence report
    """
    logger.info("=" * 80)
    logger.info("MARKET RESEARCH FRAMEWORK - SAMPLE EXECUTION")
    logger.info("=" * 80)
    logger.info("Starting market intelligence report generation...")
    logger.info("Industry: NBFC")
    logger.info("Date Range: 2026-01-01 to 2026-01-15")
    logger.info("Focus: regulatory")
    logger.info("")
    
    try:
        # Initialize orchestrator
        logger.info("Initializing Agent Orchestrator...")
        orchestrator = AgentOrchestrator()
        
        # Execute pipeline
        logger.info("Executing research pipeline...")
        report = orchestrator.execute_pipeline(
            industry="NBFC",
            from_date="2026-01-01",
            to_date="2026-01-15",
            focus="regulatory"
        )
        
        # Save report to file
        output_file = "report.json"
        with open(output_file, "w") as f:
            json.dump(report, f, indent=2)
        
        logger.info("")
        logger.info("=" * 80)
        logger.info("PIPELINE EXECUTION SUCCESSFUL")
        logger.info("=" * 80)
        logger.info(f"✓ Report saved to: {output_file}")
        logger.info(f"✓ Execution logs saved to: execution_logs.txt")
        logger.info(f"✓ Summary: {report.get('summary', 'N/A')[:100]}...")
        logger.info(f"✓ Impact radar items: {len(report.get('impact_radar', []))}")
        logger.info(f"✓ Opportunities identified: {len(report.get('opportunities', []))}")
        logger.info(f"✓ Risks identified: {len(report.get('risks', []))}")
        logger.info("")
        logger.info("To start the API server, run:")
        logger.info("  python -m uvicorn api.main:app --reload --port 8000")
        logger.info("")
        
        # Print summary to console
        print("\n" + "=" * 80)
        print("GENERATED REPORT SUMMARY")
        print("=" * 80)
        print(json.dumps(report, indent=2)[:1000] + "\n... (full report in report.json)")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {str(e)}", exc_info=True)
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
