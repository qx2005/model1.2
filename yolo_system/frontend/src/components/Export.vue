<template>
  <div class="export-container">
    <el-card class="export-card">
      <template #header>
        <div class="card-header">
          <el-icon><Switch /></el-icon>
          <span>模型转换 (Export)</span>
        </div>
      </template>
      
      <div class="export-content">
        <div class="export-form-wrapper">
          <el-form label-width="120px" label-position="left" class="export-form">
            <el-form-item label="模型路径">
              <template #label>
                <div class="form-label">
                  <el-icon><Folder /></el-icon> <span>模型路径</span>
                </div>
              </template>
              <el-input v-model="modelPath" placeholder="yolo11n.pt">
                <template #prefix><el-icon><Document /></el-icon></template>
                <template #append>
                  <el-button :icon="FolderOpened" @click="selectModelPath" />
                </template>
              </el-input>
            </el-form-item>
            <el-form-item label="目标格式">
              <template #label>
                <div class="form-label">
                  <el-icon><files /></el-icon> <span>目标格式</span>
                </div>
              </template>
              <el-select v-model="format" placeholder="Select format" style="width: 100%">
                <el-option label="ONNX" value="onnx" />
                <el-option label="TorchScript" value="torchscript" />
                <el-option label="OpenVINO" value="openvino" />
                <el-option label="TensorRT" value="engine" />
                <el-option label="CoreML" value="coreml" />
              </el-select>
            </el-form-item>
            
            <div class="action-area">
              <el-button type="primary" size="large" @click="exportModel" :loading="loading" class="export-btn" round>
                <el-icon><Download /></el-icon>
                <span>开始转换 (Start Export)</span>
              </el-button>
            </div>
          </el-form>
        </div>
        
        <transition name="el-fade-in">
          <div v-if="message" class="message-area">
            <el-alert
              :title="status === 'success' ? 'Export Successful' : 'Export Failed'"
              :type="status === 'success' ? 'success' : 'error'"
              :description="message"
              show-icon
              :closable="false"
              class="export-alert"
            />
          </div>
        </transition>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { Switch, Folder, Document, Files, Download, FolderOpened } from '@element-plus/icons-vue'

const modelPath = ref('yolo11n.pt')
const format = ref('onnx')
const loading = ref(false)
const message = ref('')
const status = ref('')

const selectModelPath = () => {
  const input = document.createElement('input')
  input.type = 'file'
  input.onchange = (e) => {
    const file = e.target.files[0]
    if (file) {
      modelPath.value = file.name
    }
  }
  input.click()
}

const exportModel = async () => {
  loading.value = true
  message.value = ''
  
  const formData = new FormData()
  formData.append('model_path', modelPath.value)
  formData.append('format', format.value)
  
  try {
    const response = await axios.post('http://localhost:8000/export', formData)
    status.value = response.data.status
    if (response.data.status === 'success') {
      message.value = `File saved at: ${response.data.path}`
    } else {
      message.value = response.data.message
    }
  } catch (error) {
    status.value = 'error'
    message.value = `Request failed: ${error.message}`
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.export-container {
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding-top: 20px;
}

.export-card {
  width: 100%;
  max-width: 800px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.export-content {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.export-form-wrapper {
  max-width: 600px;
  margin: 0 auto;
  width: 100%;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 5px;
}

.action-area {
  margin-top: 30px;
  display: flex;
  justify-content: center;
}

.export-btn {
  width: 200px;
  font-weight: bold;
}

.message-area {
  margin-top: 10px;
}

.export-alert {
  padding: 15px;
}

.export-alert :deep(.el-alert__title) {
  font-size: 16px;
  font-weight: bold;
}

.export-alert :deep(.el-alert__description) {
  font-size: 14px;
  margin-top: 5px;
}
</style>
