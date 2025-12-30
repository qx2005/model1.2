import os
import sys
import subprocess
import webbrowser
import time

def install_requirements():
    print("Checking and installing requirements...")
    requirements_path = os.path.join("backend", "requirements.txt")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_path])
    except subprocess.CalledProcessError as e:
        print(f"Error installing requirements: {e}")
        print("Please manually install packages in backend/requirements.txt")
        sys.exit(1)

def run_backend():
    print("Starting YOLO System Backend...")
    # Change directory to backend so relative paths work
    os.chdir("backend")
    
    # Run main.py
    # We use sys.executable to ensure we use the same python interpreter
    cmd = [sys.executable, "main.py"]
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\nStopping system...")

if __name__ == "__main__":
    print("========================================")
    print("   YOLO Visualization System Startup    ")
    print("========================================")
    
    # Check if we need to install requirements (simple check)
    try:
        import fastapi
        import ultralytics
        import socketio
    except ImportError:
        install_requirements()
        
    run_backend()
