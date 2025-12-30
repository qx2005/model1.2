import os
import shutil
import uuid
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import socketio
from trainer import training_manager
from ultralytics import YOLO
import cv2
import numpy as np

# Create FastAPI app
app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Socket.IO setup
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
socket_app = socketio.ASGIApp(sio, app)
training_manager.set_sio(sio)

# Mount static files for serving images/videos
os.makedirs("static", exist_ok=True)
os.makedirs("static/uploads", exist_ok=True)
os.makedirs("static/results", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Mount frontend dist
dist_path = os.path.abspath("../frontend/dist")
if os.path.exists(dist_path):
    app.mount("/assets", StaticFiles(directory=os.path.join(dist_path, "assets")), name="assets")

@app.get("/")
async def root():
    if os.path.exists(os.path.join(dist_path, "index.html")):
        return FileResponse(os.path.join(dist_path, "index.html"))
    return {"message": "YOLO System Backend is running. Frontend build not found."}

@app.post("/train/start")
async def start_training(
    model_path: str = Form("yolo11n.pt"),
    data_yaml: str = Form("coco128.yaml"),
    epochs: int = Form(10),
    batch: int = Form(16),
    imgsz: int = Form(640),
    device: str = Form("cpu")
):
    config = {
        "model_path": model_path,
        "data_yaml": data_yaml,
        "epochs": epochs,
        "batch": batch,
        "imgsz": imgsz,
        "device": device
    }
    return training_manager.start_training(config)

@app.post("/predict/image")
async def predict_image(file: UploadFile = File(...), model_path: str = Form("yolo11n.pt"), conf: float = Form(0.25)):
    try:
        # Save uploaded file
        filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = f"static/uploads/{filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Run inference
        model = YOLO(model_path)
        results = model.predict(file_path, conf=conf)
        
        # Save result
        result_filename = f"pred_{filename}"
        result_path = f"static/results/{result_filename}"
        
        # Plot and save
        for r in results:
            im_array = r.plot()  # plot a BGR numpy array of predictions
            cv2.imwrite(result_path, im_array)  # save image
            
        return {
            "status": "success", 
            "original_url": f"/static/uploads/{filename}",
            "result_url": f"/static/results/{result_filename}",
            "detections": str(results[0].boxes.data.tolist()) if len(results) > 0 else []
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/export")
async def export_model(model_path: str = Form("yolo11n.pt"), format: str = Form("onnx")):
    try:
        model = YOLO(model_path)
        export_path = model.export(format=format)
        return {"status": "success", "message": f"Model exported to {export_path}", "path": str(export_path)}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@sio.event
async def connect(sid, environ):
    print("Client connected", sid)

@sio.event
async def disconnect(sid):
    print("Client disconnected", sid)

if __name__ == "__main__":
    import uvicorn
    # Open browser automatically
    import webbrowser
    webbrowser.open("http://localhost:8000")
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
