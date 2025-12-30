import threading
import os
from ultralytics import YOLO
import socketio
import asyncio

# Global Socket.IO server instance (to be set from main.py)
sio: socketio.AsyncServer = None

class TrainingManager:
    def __init__(self):
        self.is_training = False
        self.stop_event = threading.Event()
        self.thread = None
        self.model = None

    def set_sio(self, socket_server):
        global sio
        sio = socket_server

    def on_train_epoch_end(self, trainer):
        """Callback function called at the end of each training epoch."""
        if sio:
            # Prepare data to send
            metrics = trainer.metrics
            epoch = trainer.epoch + 1
            epochs = trainer.epochs
            
            # Extract some key metrics
            # Note: The exact keys in metrics depend on the task (detect, classify, etc.)
            # For detection: 'metrics/mAP50(B)', 'train/box_loss', etc.
            
            data = {
                "epoch": epoch,
                "epochs": epochs,
                "metrics": metrics,
                # We can also capture losses if available in trainer.label_loss_items or similar
            }
            
            print(f"Epoch {epoch}/{epochs} completed.")
            
            # Since we are in a thread, we need to schedule the async emit
            asyncio.run_coroutine_threadsafe(
                sio.emit('train_progress', data),
                loop=asyncio.get_event_loop() if asyncio.get_event_loop().is_running() else asyncio.new_event_loop()
            )

    def train_task(self, model_path, data_yaml, epochs, batch, imgsz, device):
        try:
            self.is_training = True
            if sio:
                asyncio.run_coroutine_threadsafe(sio.emit('train_status', {'status': 'running'}), asyncio.new_event_loop())

            self.model = YOLO(model_path)
            
            # Add callback
            self.model.add_callback("on_train_epoch_end", self.on_train_epoch_end)
            
            # Start training
            # Note: Ultralytics doesn't support 'stopping' gracefully from outside easily without throwing an error
            # but we can try.
            results = self.model.train(
                data=data_yaml,
                epochs=epochs,
                batch=batch,
                imgsz=imgsz,
                device=device,
                project=os.path.abspath("../../runs"), # Save runs to a visible directory
                name="train_run"
            )
            
            if sio:
                asyncio.run_coroutine_threadsafe(
                    sio.emit('train_status', {'status': 'completed', 'results': str(results)}),
                    asyncio.new_event_loop()
                )

        except Exception as e:
            print(f"Training error: {e}")
            if sio:
                asyncio.run_coroutine_threadsafe(
                    sio.emit('train_status', {'status': 'error', 'message': str(e)}),
                    asyncio.new_event_loop()
                )
        finally:
            self.is_training = False

    def start_training(self, config):
        if self.is_training:
            return {"status": "error", "message": "Training is already in progress"}
        
        self.stop_event.clear()
        
        model_path = config.get('model_path', 'yolo11n.pt')
        data_yaml = config.get('data_yaml', 'coco128.yaml')
        epochs = int(config.get('epochs', 10))
        batch = int(config.get('batch', 16))
        imgsz = int(config.get('imgsz', 640))
        device = config.get('device', 'cpu') # 'cpu' or '0'

        self.thread = threading.Thread(
            target=self.train_task,
            args=(model_path, data_yaml, epochs, batch, imgsz, device)
        )
        self.thread.start()
        return {"status": "success", "message": "Training started"}

    def stop_training(self):
        # This is a hard stop and might not work perfectly with YOLO's internal loop
        # But we can try to signal or just accept we can't easily stop it without killing the process
        if self.is_training:
             # In a real robust app, we might need process isolation to kill it.
             # For now, we just update status.
             return {"status": "warning", "message": "Stopping not fully supported in this simple mode. Please wait for epoch end or restart backend."}
        return {"status": "info", "message": "No training running"}

training_manager = TrainingManager()
