#!/bin/bash
# PythonAnywhere Deployment Script for Email Open Tracker
# Run this script in your PythonAnywhere Bash console

set -e  # Exit on any error

echo "🚀 Deploying Email Open Tracker to PythonAnywhere"
echo "=================================================="

# Get username from current directory
USERNAME=$(whoami)
PROJECT_DIR="/home/$USERNAME/tracker"

echo "Username: $USERNAME"
echo "Project directory: $PROJECT_DIR"

# Check if project directory exists
if [ ! -d "$PROJECT_DIR" ]; then
    echo "❌ Project directory not found: $PROJECT_DIR"
    echo "Please upload your project files first."
    exit 1
fi

cd "$PROJECT_DIR"

echo ""
echo "📦 Installing Python dependencies..."

# Create virtual environment if it doesn't exist
if [ ! -d "/home/$USERNAME/.virtualenvs/tracker-venv" ]; then
    echo "Creating virtual environment..."
    mkvirtualenv --python=python3.10 tracker-venv
else
    echo "Virtual environment already exists, activating..."
    workon tracker-venv
fi

# Install requirements
echo "Installing requirements..."
pip install -r requirements.txt

echo ""
echo "🗄️ Setting up database..."

# Create database if it doesn't exist
if [ ! -f "tracking.db" ]; then
    echo "Creating database..."
    sqlite3 tracking.db < tracking_schema.sql
    echo "✅ Database created successfully"
else
    echo "Database already exists"
fi

echo ""
echo "⚙️ Configuring environment..."

# Check if .env exists
if [ ! -f ".env" ]; then
    if [ -f "env.example" ]; then
        echo "Creating .env from template..."
        cp env.example .env
        echo "⚠️  Please edit .env file with your configuration:"
        echo "   - Set TRACKING_SECRET to a long random string"
        echo "   - Verify TRACKING_DB path"
        echo ""
        echo "You can edit it with: nano .env"
    else
        echo "❌ No .env or env.example file found"
        exit 1
    fi
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🔧 Next steps for web app configuration:"
echo "1. Go to the Web tab in PythonAnywhere"
echo "2. Click 'Add a new web app'"
echo "3. Choose 'Manual configuration'"
echo "4. Select 'Python 3.10'"
echo "5. Configure:"
echo "   - Source code: $PROJECT_DIR"
echo "   - Working directory: $PROJECT_DIR"
echo "   - Virtualenv: /home/$USERNAME/.virtualenvs/tracker-venv"
echo "   - Entry point: tracking_server:app"
echo "6. Click 'Reload'"
echo ""
echo "🧪 Test your deployment:"
echo "   - Health check: https://$USERNAME.pythonanywhere.com/healthz"
echo "   - Should return: {\"ok\": true}"
echo ""
echo "📊 Generate tracking URLs:"
echo "   python generate_tracking_url.py --email test@example.com --campaign 1"
echo ""
echo "📈 View reports:"
echo "   python report_opens.py"
echo ""
echo "🎉 Deployment script completed!"
echo "Remember to configure your web app and test the endpoints."
