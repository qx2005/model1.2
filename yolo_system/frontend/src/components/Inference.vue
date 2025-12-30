<template>
  <div class="inference-container">
    <el-row :gutter="24">
      <el-col :span="8" :xs="24">
        <el-card class="config-card">
          <template #header>
            <div class="card-header">
              <el-icon><Setting /></el-icon>
              <span>推理配置 (Config)</span>
            </div>
          </template>
          <el-form label-width="100px" label-position="top" class="config-form">
            <el-form-item label="模型路径">
               <el-input v-model="modelPath" placeholder="yolo11n.pt">
                 <template #prefix><el-icon><Document /></el-icon></template>
                 <template #append>
                   <el-button :icon="FolderOpened" @click="selectModelPath" />
                 </template>
               </el-input>
            </el-form-item>
            <el-form-item label="置信度阈值">
              <div class="slider-container">
                <el-slider v-model="conf" :min="0" :max="1" :step="0.05" show-input />
              </div>
            </el-form-item>
            
            <el-form-item label="上传图片">
              <el-upload
                class="upload-demo"
                drag
                action=""
                :auto-upload="false"
                :on-change="handleFileChange"
                :show-file-list="false"
                accept="image/*"
              >
                <div v-if="selectedFileUrl" class="preview-container">
                   <img :src="selectedFileUrl" class="upload-preview" />
                   <div class="re-upload-mask">
                     <el-icon><UploadFilled /></el-icon>
                     <span>点击或拖拽更换</span>
                   </div>
                </div>
                <div v-else class="upload-placeholder">
                  <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                  <div class="el-upload__text">
                    Drop file here or <em>click to upload</em>
                  </div>
                </div>
              </el-upload>
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" size="large" @click="runInference" :disabled="!selectedFile" :loading="loading" class="full-width-btn" round>
                <el-icon><VideoPlay /></el-icon>
                <span>开始推理 (Run Inference)</span>
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
      
      <el-col :span="16" :xs="24">
        <el-card class="result-card" body-style="padding: 0; height: 100%; display: flex; flex-direction: column;">
          <template #header>
            <div class="card-header">
              <el-icon><Picture /></el-icon>
              <span>推理结果 (Result)</span>
            </div>
          </template>
          
          <div class="result-display" v-loading="loading" element-loading-text="Running Inference..." element-loading-background="rgba(255, 255, 255, 0.8)">
            <div v-if="resultUrl" class="result-content">
              <div class="image-wrapper">
                <img :src="getFullUrl(resultUrl)" class="result-image" />
              </div>
              <div class="detection-info" v-if="detections && detections.length > 0">
                 <el-alert title="Detection Successful" type="success" :closable="false" show-icon>
                   <template #default>
                     <div class="detection-list">
                       Found {{ JSON.parse(detections).length }} objects.
                     </div>
                   </template>
                 </el-alert>
              </div>
            </div>
            <div v-else class="placeholder">
              <el-empty description="请上传图片并开始推理 (Upload image to start)" />
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { Setting, Document, UploadFilled, VideoPlay, Picture } from '@element-plus/icons-vue'

const modelPath = ref('yolo11n.pt')
const conf = ref(0.25)
const selectedFile = ref(null)
const selectedFileUrl = ref('')
const loading = ref(false)
const resultUrl = ref('')
const detections = ref('')

const handleFileChange = (file) => {
  selectedFile.value = file.raw
  selectedFileUrl.value = URL.createObjectURL(file.raw)
  // Reset result
  resultUrl.value = ''
  detections.value = ''
}

const getFullUrl = (path) => {
  return `http://localhost:8000${path}`
}

const runInference = async () => {
  if (!selectedFile.value) return
  
  loading.value = true
  const formData = new FormData()
  formData.append('file', selectedFile.value)
  formData.append('model_path', modelPath.value)
  formData.append('conf', conf.value)
  
  try {
    const response = await axios.post('http://localhost:8000/predict/image', formData)
    if (response.data.status === 'success') {
      resultUrl.value = response.data.result_url
      detections.value = response.data.detections
    } else {
      alert('Error: ' + response.data.message)
    }
  } catch (error) {
    alert('Request failed: ' + error.message)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.inference-container {
  height: 100%;
}
.el-row {
  height: 100%;
}
.config-card, .result-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}
.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
}
.config-form {
  padding: 10px;
}
.full-width-btn {
  width: 100%;
  margin-top: 10px;
  letter-spacing: 1px;
  font-weight: bold;
}
.result-display {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  background-color: #f5f7fa;
}
.result-content {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 20px;
  gap: 20px;
  overflow-y: auto;
}
.image-wrapper {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0,0,0,0.05);
  padding: 10px;
  min-height: 300px;
}
.result-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}
.placeholder {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Upload styles */
.upload-demo {
  width: 100%;
}
.upload-demo :deep(.el-upload) {
  width: 100%;
}
.upload-demo :deep(.el-upload-dragger) {
  width: 100%;
  padding: 0;
  height: 180px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #8c939d;
}

.preview-container {
  width: 100%;
  height: 100%;
  position: relative;
  overflow: hidden;
}

.upload-preview {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.re-upload-mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
}

.preview-container:hover .re-upload-mask {
  opacity: 1;
}
</style>
