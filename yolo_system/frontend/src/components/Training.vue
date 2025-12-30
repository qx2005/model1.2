<template>
  <div class="training-container">
    <el-row :gutter="24">
      <el-col :span="8" :xs="24">
        <el-card class="config-card">
          <template #header>
            <div class="card-header">
              <el-icon><Setting /></el-icon>
              <span>训练配置 (Configuration)</span>
            </div>
          </template>
          <el-form :model="form" label-width="120px" label-position="left" class="config-form">
            <el-form-item label="模型路径">
              <template #label>
                <div class="form-label">
                  <el-icon><Folder /></el-icon> <span>模型路径</span>
                </div>
              </template>
              <el-input v-model="form.model_path" placeholder="e.g. yolo11n.pt">
                 <template #prefix>
                  <el-icon><Document /></el-icon>
                </template>
                <template #append>
                  <el-button :icon="FolderOpened" @click="selectFile('model_path')" />
                </template>
              </el-input>
            </el-form-item>
            <el-form-item label="数据配置">
              <template #label>
                 <div class="form-label">
                  <el-icon><Files /></el-icon> <span>数据配置</span>
                </div>
              </template>
              <el-input v-model="form.data_yaml" placeholder="e.g. coco128.yaml">
                <template #prefix>
                  <el-icon><Document /></el-icon>
                </template>
                <template #append>
                  <el-button :icon="FolderOpened" @click="selectFile('data_yaml')" />
                </template>
              </el-input>
            </el-form-item>
            
            <div class="form-divider">参数设置 (Hyperparameters)</div>
            
            <el-form-item label="轮次 (Epochs)">
               <el-input-number v-model="form.epochs" :min="1" :max="1000" controls-position="right" style="width: 100%" />
            </el-form-item>
            <el-form-item label="批次 (Batch)">
              <el-input-number v-model="form.batch" :min="1" :max="128" controls-position="right" style="width: 100%" />
            </el-form-item>
            <el-form-item label="图尺寸 (Imgsz)">
              <el-input-number v-model="form.imgsz" :min="32" :step="32" controls-position="right" style="width: 100%" />
            </el-form-item>
             <el-form-item label="设备 (Device)">
              <el-select v-model="form.device" style="width: 100%">
                <el-option label="CPU" value="cpu" />
                <el-option label="GPU (0)" value="0" />
                <el-option label="GPU (1)" value="1" />
              </el-select>
            </el-form-item>
            
            <el-form-item class="submit-btn-container">
              <el-button type="primary" size="large" @click="startTraining" :loading="loading" class="start-btn" round>
                <el-icon><VideoPlay /></el-icon>
                <span>开始训练 (Start Training)</span>
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
      <el-col :span="16" :xs="24">
        <el-card class="log-card" body-style="padding: 0; height: 100%; display: flex; flex-direction: column;">
          <template #header>
            <div class="card-header">
              <el-icon><Monitor /></el-icon>
              <span>训练日志 (Logs)</span>
              <el-tag v-if="loading" type="success" effect="dark" size="small" class="status-tag">Running</el-tag>
              <el-tag v-else type="info" effect="plain" size="small" class="status-tag">Idle</el-tag>
            </div>
          </template>
          <div class="log-container-wrapper">
            <div class="log-container" ref="logContainer">
              <div v-if="logs.length === 0" class="empty-log">Waiting for training to start...</div>
              <div v-for="(log, index) in logs" :key="index" class="log-line">
                <span class="log-prefix">&gt;</span> {{ log }}
              </div>
            </div>
          </div>
          <div class="progress-bar-container" v-if="loading || progress > 0">
             <div class="progress-info">
               <span>Progress</span>
               <span>{{ progress }}%</span>
             </div>
             <el-progress :percentage="progress" :stroke-width="12" striped striped-flow :show-text="false" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
import axios from 'axios'
import io from 'socket.io-client'
import { Setting, Folder, Files, Document, VideoPlay, Monitor, FolderOpened } from '@element-plus/icons-vue'

const form = ref({
  model_path: 'yolo11n.pt',
  data_yaml: 'coco128.yaml',
  epochs: 10,
  batch: 16,
  imgsz: 640,
  device: 'cpu'
})

const selectFile = (field) => {
  const input = document.createElement('input')
  input.type = 'file'
  input.onchange = (e) => {
    const file = e.target.files[0]
    if (file) {
      form.value[field] = file.name
    }
  }
  input.click()
}

const loading = ref(false)
const logs = ref([])
const progress = ref(0)
const logContainer = ref(null)
let socket = null

const scrollToBottom = () => {
  nextTick(() => {
    if (logContainer.value) {
      logContainer.value.scrollTop = logContainer.value.scrollHeight
    }
  })
}

watch(logs.value, () => {
  scrollToBottom()
})

onMounted(() => {
  socket = io('http://localhost:8000')
  
  socket.on('connect', () => {
    logs.value.push('System connected. Ready to train.')
  })
  
  socket.on('train_status', (data) => {
    if (data.status === 'running') {
       logs.value.push('--- Training Started ---')
    } else if (data.status === 'completed') {
       logs.value.push('--- Training Completed Successfully ---')
       loading.value = false
       progress.value = 100
    } else if (data.status === 'error') {
       logs.value.push(`Error: ${data.message}`)
       loading.value = false
    } else {
       logs.value.push(`Status: ${data.status}`)
    }
    scrollToBottom()
  })
  
  socket.on('train_progress', (data) => {
    const epoch = data.epoch
    const epochs = data.epochs
    progress.value = Math.round((epoch / epochs) * 100)
    
    // Pretty print metrics
    let logMsg = `Epoch ${epoch}/${epochs}`
    if (data.metrics) {
        // Just extract mAP50 if available for cleaner log, or just raw
        // YOLO usually gives a dict. Let's try to format it a bit if possible
        try {
           const map50 = data.metrics['metrics/mAP50(B)'] || data.metrics['metrics/mAP50']
           if (map50 !== undefined) {
             logMsg += ` | mAP50: ${map50.toFixed(4)}`
           }
        } catch(e) {}
    }
    logs.value.push(logMsg)
    scrollToBottom()
  })
})

onUnmounted(() => {
  if (socket) socket.disconnect()
})

const startTraining = async () => {
  loading.value = true
  progress.value = 0
  logs.value = [] // Clear logs on new run
  logs.value.push('Initializing training process...')
  
  const formData = new FormData()
  for (const key in form.value) {
    formData.append(key, form.value[key])
  }
  
  try {
    const response = await axios.post('http://localhost:8000/train/start', formData)
    if (response.data.status === 'error') {
        logs.value.push(`Start Failed: ${response.data.message}`)
        loading.value = false
    } else {
        logs.value.push(response.data.message)
    }
  } catch (error) {
    logs.value.push(`Network Request failed: ${error.message}`)
    loading.value = false
  }
}
</script>

<style scoped>
.training-container {
  height: 100%;
}

.el-row {
  height: 100%;
}

.config-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.log-card {
  height: 100%;
  background-color: #1e1e1e; /* Dark theme for logs */
  border-color: #333;
}

.log-card :deep(.el-card__header) {
  background-color: #252526;
  border-bottom: 1px solid #333;
  color: #ccc;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-tag {
  margin-left: auto;
}

.config-form {
  padding: 10px 0;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 5px;
}

.form-divider {
  margin: 20px 0 15px;
  font-size: 14px;
  font-weight: 600;
  color: #909399;
  border-bottom: 1px solid #eee;
  padding-bottom: 5px;
}

.submit-btn-container {
  margin-top: 30px;
  margin-bottom: 0;
  display: flex;
  justify-content: center;
}

.start-btn {
  width: 100%;
  font-weight: bold;
  letter-spacing: 1px;
}

.log-container-wrapper {
  flex: 1;
  background-color: #1e1e1e;
  overflow: hidden;
  position: relative;
}

.log-container {
  height: 100%;
  overflow-y: auto;
  padding: 15px;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  color: #d4d4d4;
  line-height: 1.5;
}

.log-line {
  margin-bottom: 4px;
  word-break: break-all;
}

.log-prefix {
  color: #4ec9b0;
  margin-right: 5px;
  font-weight: bold;
}

.empty-log {
  color: #666;
  text-align: center;
  margin-top: 50px;
  font-style: italic;
}

.progress-bar-container {
  padding: 15px 20px;
  background-color: #252526;
  border-top: 1px solid #333;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  color: #ccc;
  font-size: 12px;
  margin-bottom: 5px;
}

/* Custom Scrollbar for logs */
.log-container::-webkit-scrollbar {
  width: 10px;
}

.log-container::-webkit-scrollbar-track {
  background: #1e1e1e; 
}
 
.log-container::-webkit-scrollbar-thumb {
  background: #424242; 
  border-radius: 5px;
}

.log-container::-webkit-scrollbar-thumb:hover {
  background: #555; 
}
</style>
