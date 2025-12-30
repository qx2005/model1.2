<template>
  <div class="common-layout">
    <el-container class="main-container">
      <el-header class="app-header">
        <div class="header-content">
          <el-icon class="logo-icon" :size="32"><Monitor /></el-icon>
          <h1>YOLO Visualization System</h1>
        </div>
      </el-header>
      <el-main class="app-main">
        <el-tabs v-model="activeTab" type="border-card" class="main-tabs">
          <el-tab-pane name="training">
            <template #label>
              <span class="tab-label">
                <el-icon><DataLine /></el-icon>
                <span>模型训练 (Training)</span>
              </span>
            </template>
            <Training />
          </el-tab-pane>
          <el-tab-pane name="inference">
            <template #label>
              <span class="tab-label">
                <el-icon><Picture /></el-icon>
                <span>模型推理 (Inference)</span>
              </span>
            </template>
            <Inference />
          </el-tab-pane>
          <el-tab-pane name="export">
            <template #label>
              <span class="tab-label">
                <el-icon><Switch /></el-icon>
                <span>模型转换 (Export)</span>
              </span>
            </template>
            <Export />
          </el-tab-pane>
        </el-tabs>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Monitor, DataLine, Picture, Switch } from '@element-plus/icons-vue'
import Training from './components/Training.vue'
import Inference from './components/Inference.vue'
import Export from './components/Export.vue'

const activeTab = ref('training')
</script>

<style>
body {
  margin: 0;
  padding: 0;
  background-color: #f0f2f5;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}

.main-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #1c6ea4 0%, #2388c9 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
  z-index: 10;
  padding: 0 20px;
}

.header-content {
  height: 60px;
  display: flex;
  align-items: center;
  gap: 15px;
}

.header-content h1 {
  margin: 0;
  font-size: 22px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.app-main {
  padding: 20px;
  flex: 1;
  overflow: hidden; /* Prevent double scrollbars if tabs content scrolls */
}

.main-tabs {
  height: 100%;
  display: flex;
  flex-direction: column;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border: none;
  border-radius: 8px;
}

.main-tabs .el-tabs__content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 15px;
}

/* Global Card Styles Override */
.el-card {
  border-radius: 8px;
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0,0,0,0.05);
  transition: all 0.3s ease;
}

.el-card:hover {
  box-shadow: 0 4px 16px 0 rgba(0,0,0,0.1);
}

.el-card__header {
  padding: 15px 20px;
  border-bottom: 1px solid #ebeef5;
  background-color: #fafafa;
  font-weight: 600;
  font-size: 16px;
  color: #303133;
}
</style>
