import uvicorn
from fastapi import FastAPI
from api.routes import router as api_router
from utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="Resume Analyzer API",
    description="API for extracting and analyzing candidate resumes.",
    version="1.0.0"
)

# Include the API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def health_check():
    """Health check endpoint to ensure API is running."""
    return {"status": "healthy", "service": "Resume Analyzer API"}

if __name__ == "__main__":
    logger.info("Starting Resume Analyzer API server...")
    # Run the server on localhost port 8000
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
