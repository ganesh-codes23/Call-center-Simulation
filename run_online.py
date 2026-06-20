"""
Run the Call Center website with ngrok tunneling
This makes your local app accessible from anywhere on the internet
"""
import subprocess
import sys
import time
import os

def setup_ngrok():
    """Download and setup ngrok if not present"""
    ngrok_path = "D:\\Call 2\\ngrok\\ngrok.exe"
    
    if not os.path.exists(ngrok_path):
        print("⚠️  ngrok not found. Please:")
        print("1. Download from: https://ngrok.com/download")
        print("2. Extract to: D:\\Call 2\\ngrok")
        print("3. Run this script again")
        sys.exit(1)
    
    return ngrok_path

def main():
    ngrok_path = setup_ngrok()
    
    print("=" * 60)
    print("🚀 Call Center Website - Online Access Setup")
    print("=" * 60)
    
    # Start Flask app
    print("\n▶️  Starting Flask application...")
    flask_process = subprocess.Popen(
        [".venv\\Scripts\\python", "app.py"],
        cwd="D:\\Call 2"
    )
    
    time.sleep(3)  # Wait for Flask to start
    
    # Start ngrok tunnel
    print("▶️  Starting ngrok tunnel...")
    print("\n" + "=" * 60)
    print("📡 Creating public link to your website...")
    print("=" * 60)
    
    subprocess.run([
        ngrok_path,
        "http",
        "5000",
        "--inspect=true"
    ])

if __name__ == '__main__':
    os.chdir("D:\\Call 2")
    main()
