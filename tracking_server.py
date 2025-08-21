import os
import sqlite3
import hmac
import hashlib
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Email Open Tracker", version="1.0.0")

# Configuration
TRACKING_SECRET = os.getenv("TRACKING_SECRET")
TRACKING_DB = os.getenv("TRACKING_DB")

if not TRACKING_SECRET:
    raise ValueError("TRACKING_SECRET environment variable is required")
if not TRACKING_DB:
    raise ValueError("TRACKING_DB environment variable is required")

def get_db_connection():
    """Create and return a database connection"""
    conn = sqlite3.connect(TRACKING_DB)
    conn.row_factory = sqlite3.Row
    return conn

def validate_token(token: str, campaign_idx: Optional[int] = None, email: Optional[str] = None) -> bool:
    """Validate token using HMAC-SHA256"""
    if not token:
        return False
    
    # Create expected signature
    message = f"{token}"
    if campaign_idx is not None:
        message += f":{campaign_idx}"
    if email:
        message += f":{email}"
    
    expected_signature = hmac.new(
        TRACKING_SECRET.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    # Extract signature from token (assuming format: data.signature)
    if '.' in token:
        data_part, signature = token.rsplit('.', 1)
        return hmac.compare_digest(signature, expected_signature)
    
    return False

def log_email_open(token: str, campaign_idx: Optional[int], email: Optional[str], 
                   ip: str, user_agent: str):
    """Log email open to database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO opens (token, campaign_idx, email, ip, user_agent, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (token, campaign_idx, email, ip, user_agent, datetime.now()))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Logged email open: token={token}, campaign={campaign_idx}, email={email}, ip={ip}")
        
    except Exception as e:
        logger.error(f"Error logging email open: {e}")
        conn.close()

@app.get("/healthz")
async def health_check():
    """Health check endpoint"""
    return {"ok": True}

@app.get("/o/{token}.png")
async def track_email_open(token: str, request: Request):
    """Track email open and return 1x1 transparent PNG"""
    try:
        # Extract query parameters
        campaign_idx = request.query_params.get("c")
        email = request.query_params.get("e")
        
        # Parse campaign_idx if provided
        campaign_idx_int = None
        if campaign_idx:
            try:
                campaign_idx_int = int(campaign_idx)
            except ValueError:
                pass
        
        # Validate token
        if not validate_token(token, campaign_idx_int, email):
            logger.warning(f"Invalid token: {token}")
            raise HTTPException(status_code=400, detail="Invalid token")
        
        # Get client information
        ip = request.client.host
        user_agent = request.headers.get("user-agent", "")
        
        # Log the email open
        log_email_open(token, campaign_idx_int, email, ip, user_agent)
        
        # Return 1x1 transparent PNG
        # This is a minimal 1x1 transparent PNG file
        png_data = bytes([
            0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 0x00, 0x00, 0x00, 0x0D,
            0x49, 0x48, 0x44, 0x52, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
            0x08, 0x06, 0x00, 0x00, 0x00, 0x1F, 0x15, 0xC4, 0x89, 0x00, 0x00, 0x00,
            0x0A, 0x49, 0x44, 0x41, 0x54, 0x78, 0x9C, 0x63, 0x00, 0x01, 0x00, 0x00,
            0x05, 0x00, 0x01, 0x0D, 0x0A, 0x2D, 0xB4, 0x00, 0x00, 0x00, 0x00, 0x49,
            0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82
        ])
        
        return Response(
            content=png_data,
            media_type="image/png",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error tracking email open: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
