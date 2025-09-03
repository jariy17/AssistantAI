#!/bin/bash

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements if needed
if [ ! -f "venv/.requirements_installed" ]; then
    echo "Installing AssistantAGI..."
    pip install -e .
    
    echo "Installing Streamlit requirements..."
    pip install -r requirements_streamlit.txt
    
    # Create a marker file to indicate requirements are installed
    touch venv/.requirements_installed
fi

# Start Flask server in the background
echo "Starting Flask server..."
python flask_server.py &
FLASK_PID=$!

# Wait for Flask server to start
echo "Waiting for Flask server to start..."
sleep 3

# Start Streamlit app
echo "Starting Streamlit app..."
streamlit run streamlit_app.py

# When Streamlit is closed, kill the Flask server
echo "Shutting down Flask server..."
kill $FLASK_PID
