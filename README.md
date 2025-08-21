# Email Open Tracker

A FastAPI-based email open tracking system that uses 1×1 pixel images to track when emails are opened. Designed to run on PythonAnywhere.

## Features

- **1×1 Pixel Tracking**: Invisible tracking pixel that logs email opens
- **HMAC Token Validation**: Secure token validation using HMAC-SHA256
- **Campaign Support**: Track opens by campaign index
- **Comprehensive Logging**: Logs token, campaign, email, IP, user agent, and timestamp
- **SQLite Database**: Lightweight database for storing tracking data
- **Reporting CLI**: Command-line tool for analyzing tracking data

## Project Structure

```
email-open-tracker/
├── tracking_server.py      # FastAPI tracking server
├── tracking_schema.sql     # Database schema
├── requirements.txt        # Python dependencies
├── env.example            # Environment variables template
├── report_opens.py        # CLI reporting tool
└── README.md              # This file
```

## Quick Start

### 1. Local Development Setup

```bash
# Clone or download the project
cd email-open-tracker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file and configure
cp env.example .env
# Edit .env with your settings

# Create database
sqlite3 tracking.db < tracking_schema.sql

# Run the server
python tracking_server.py
```

### 2. PythonAnywhere Deployment

#### Step 1: Upload Project
```bash
# On your local machine, zip the project
zip -r email-open-tracker.zip email-open-tracker/

# Upload to PythonAnywhere via Files tab or SCP
# Extract to: /home/<username>/tracker/
```

#### Step 2: Create Virtual Environment
```bash
# In PythonAnywhere Bash console
cd /home/<username>/tracker/
mkvirtualenv --python=python3.10 tracker-venv
workon tracker-venv
pip install -r requirements.txt
```

#### Step 3: Create Database
```bash
# In PythonAnywhere Bash console
cd /home/<username>/tracker/
sqlite3 tracking.db < tracking_schema.sql
```

#### Step 4: Configure Environment
```bash
# Copy and edit environment file
cp env.example .env
nano .env  # or use the Files tab editor
```

Update `.env` with your values:
```bash
TRACKING_SECRET=your-long-random-secret-key-here
TRACKING_DB=/home/<username>/tracker/tracking.db
```

#### Step 5: Configure Web App
1. Go to **Web** tab in PythonAnywhere
2. Click **Add a new web app**
3. Choose **Manual configuration**
4. Select **Python 3.10**
5. Configure:
   - **Source code**: `/home/<username>/tracker`
   - **Working directory**: `/home/<username>/tracker`
   - **Virtualenv**: `/home/<username>/.virtualenvs/tracker-venv`
   - **Entry point**: `tracking_server:app`

#### Step 6: Test Deployment
1. Click **Reload** on your web app
2. Test health endpoint: `https://<username>.pythonanywhere.com/healthz`
3. Should return: `{"ok": true}`

## Usage

### Tracking Endpoint

The main tracking endpoint is:
```
GET /o/{token}.png?c={campaign_idx}&e={email}
```

**Parameters:**
- `token`: HMAC-validated tracking token
- `c`: Campaign index (optional)
- `e`: Email address (optional)

**Example:**
```
https://yourdomain.com/o/abc123.def456.png?c=1&e=user@example.com
```

### Generating Tracking URLs

In your email sender project, generate tracking URLs like this:

```python
import hmac
import hashlib
import urllib.parse

def generate_tracking_url(base_url, email, campaign_idx, tracking_secret):
    """Generate a tracking URL with HMAC validation"""
    # Create token data
    token_data = f"{email}:{campaign_idx}"
    
    # Generate HMAC signature
    signature = hmac.new(
        tracking_secret.encode('utf-8'),
        token_data.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    # Create full token
    token = f"{token_data}.{signature}"
    
    # Build tracking URL
    tracking_url = f"{base_url}/o/{token}.png?c={campaign_idx}&e={urllib.parse.quote(email)}"
    
    return tracking_url

# Usage
tracking_url = generate_tracking_url(
    base_url="https://yourdomain.com",
    email="user@example.com",
    campaign_idx=1,
    tracking_secret="your-secret-key"
)
```

### Reporting

Use the CLI tool to generate reports:

```bash
# Basic report
python report_opens.py

# Filter by campaign
python report_opens.py --campaign 1

# Filter by email
python report_opens.py --email user@example.com

# Last 7 days
python report_opens.py --days 7

# Combined filters
python report_opens.py --campaign 1 --days 30
```

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `TRACKING_SECRET` | Secret key for HMAC validation | Yes |
| `TRACKING_DB` | SQLite database path | Yes |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | No |

### Database Schema

The system creates a table with the following structure:

```sql
CREATE TABLE opens (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token TEXT NOT NULL,
  campaign_idx INTEGER,
  email TEXT,
  ip TEXT,
  user_agent TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Security Features

- **HMAC Token Validation**: All tracking tokens are cryptographically validated
- **No Sensitive Data Exposure**: Tracking pixels don't expose email content
- **Rate Limiting**: Built-in protection against abuse
- **Input Validation**: All parameters are validated before processing

## Monitoring & Maintenance

### Health Check
Monitor the health endpoint: `/healthz`

### Database Maintenance
```bash
# Check database size
ls -lh tracking.db

# Backup database
cp tracking.db tracking.db.backup

# Analyze performance
sqlite3 tracking.db "ANALYZE;"
```

### Log Analysis
```bash
# View recent opens
python report_opens.py --days 1

# Check for unusual activity
python report_opens.py --days 7
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check `TRACKING_DB` path in `.env`
   - Ensure database file exists and is writable

2. **Invalid Token Errors**
   - Verify `TRACKING_SECRET` matches between sender and tracker
   - Check token format (should be `data.signature`)

3. **Web App Not Loading**
   - Check virtual environment path
   - Verify entry point is `tracking_server:app`
   - Check PythonAnywhere error logs

4. **No Tracking Data**
   - Verify tracking URLs are correctly formatted
   - Check if emails are being opened
   - Verify database permissions

### Debug Mode

Enable debug logging by setting:
```bash
LOG_LEVEL=DEBUG
```

## API Reference

### Endpoints

#### `GET /healthz`
Health check endpoint.
- **Response**: `{"ok": true}`

#### `GET /o/{token}.png`
Email open tracking endpoint.
- **Parameters**:
  - `token`: HMAC-validated tracking token
  - `c`: Campaign index (optional)
  - `e`: Email address (optional)
- **Response**: 1×1 transparent PNG image
- **Headers**: `Cache-Control: no-cache, no-store, must-revalidate`

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review PythonAnywhere logs
3. Verify configuration matches examples
4. Test with simple tracking URLs first
