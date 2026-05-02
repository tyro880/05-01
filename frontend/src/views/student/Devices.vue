<template>
  <div class="devices-page">
    <el-card class="page-header-card">
      <template #header>
        <div class="card-header">
          <span>设备列表</span>
          <el-input
            v-model="searchText"
            placeholder="搜索设备名称/型号/位置"
            prefix-icon="Search"
            style="width: 300px"
            clearable
          />
        </div>
      </template>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="8" v-for="device in filteredDevices" :key="device.id">
        <el-card class="device-card" shadow="hover">
          <template #header>
            <div class="device-header">
              <span class="device-name">{{ device.name }}</span>
              <el-tag :type="device.status === 'available' ? 'success' : 'danger'">
                {{ device.status === 'available' ? '可用' : '不可用' }}
              </el-tag>
            </div>
          </template>
          <div class="device-info">
            <p><el-icon><Monitor /></el-icon> 型号：{{ device.model || '暂无' }}</p>
            <p><el-icon><Location /></el-icon> 位置：{{ device.location || '暂无' }}</p>
          </div>
          <el-button
            type="primary"
            :disabled="device.status !== 'available'"
            class="reserve-btn"
            @click="handleReserve(device)"
          >
            <el-icon><Calendar /></el-icon>
            预约
          </el-button>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="dialogVisible" title="预约设备" width="500px">
      <el-form
        ref="reserveFormRef"
        :model="reserveForm"
        :rules="reserveRules"
        label-width="80px"
      >
        <el-form-item label="设备名称">
          <el-input :value="currentDevice?.name" disabled />
        </el-form-item>
        <el-form-item label="预约日期" prop="date">
          <el-date-picker
            v-model="reserveForm.date"
            type="date"
            placeholder="选择日期"
            :disabled-date="disabledDate"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="预约时段" prop="timeSlot">
          <el-select v-model="reserveForm.timeSlot" placeholder="选择时段" style="width: 100%">
            <el-option
              v-for="slot in timeSlots"
              :key="slot.value"
              :label="slot.label"
              :value="slot.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="用途" prop="purpose">
          <el-input
            v-model="reserveForm.purpose"
            type="textarea"
            :rows="3"
            placeholder="请输入使用用途"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitReserve">
          确认预约
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const searchText = ref('')
const devices = ref([])
const dialogVisible = ref(false)
const currentDevice = ref(null)
const reserveFormRef = ref(null)
const submitting = ref(false)

const reserveForm = reactive({
  date: '',
  timeSlot: '',
  purpose: ''
})

const reserveRules = {
  date: [{ required: true, message: '请选择日期', trigger: 'change' }],
  timeSlot: [{ required: true, message: '请选择时段', trigger: 'change' }]
}

const timeSlots = [
  { label: '09:00 - 10:00', value: '09:00-10:00' },
  { label: '10:00 - 11:00', value: '10:00-11:00' },
  { label: '11:00 - 12:00', value: '11:00-12:00' },
  { label: '14:00 - 15:00', value: '14:00-15:00' },
  { label: '15:00 - 16:00', value: '15:00-16:00' },
  { label: '16:00 - 17:00', value: '16:00-17:00' }
]

const filteredDevices = computed(() => {
  if (!searchText.value) return devices.value
  const keyword = searchText.value.toLowerCase()
  return devices.value.filter(
    d => d.name.toLowerCase().includes(keyword) ||
         (d.model && d.model.toLowerCase().includes(keyword)) ||
         (d.location && d.location.toLowerCase().includes(keyword))
  )
})

const disabledDate = (time) => {
  return time.getTime() < Date.now() - 8.64e7
}

const getDevices = async () => {
  try {
    const res = await request.get('/devices')
    if (Array.isArray(res)) {
      devices.value = res.map(item => ({
        id: item.id || null,
        name: item.name || '未知设备',
        model: item.model || '',
        location: item.location || '',
        status: item.status || 'unavailable'
      }))
    } else {
      devices.value = []
    }
  } catch (error) {
    console.error('获取设备列表失败:', error)
    devices.value = []
  }
}

const handleReserve = (device) => {
  currentDevice.value = device
  reserveForm.date = ''
  reserveForm.timeSlot = ''
  reserveForm.purpose = ''
  dialogVisible.value = true
}

const submitReserve = async () => {
  if (!reserveFormRef.value) return
  
  const valid = await reserveFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitting.value = true
  try {
    await request.post('/reservations', {
      device_id: currentDevice.value.id,
      date: reserveForm.date,
      time_slot: reserveForm.timeSlot,
      purpose: reserveForm.purpose
    })
    ElMessage.success('预约成功！')
    dialogVisible.value = false
  } catch (error) {
    console.error('预约失败:', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  getDevices()
})
</script>

<style scoped>
.devices-page {
  padding-bottom: 20px;
}

.page-header-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 18px;
  font-weight: 500;
}

.device-card {
  margin-bottom: 20px;
  transition: transform 0.3s;
}

.device-card:hover {
  transform: translateY(-5px);
}

.device-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.device-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.device-info {
  padding: 10px 0;
}

.device-info p {
  margin: 8px 0;
  color: #606266;
  display: flex;
  align-items: center;
}

.device-info p .el-icon {
  margin-right: 8px;
}

.reserve-btn {
  width: 100%;
  margin-top: 10px;
}
</style>
