<template>
  <div class="devices-page">
    <el-card class="page-header-card">
      <template #header>
        <div class="card-header">
          <span>设备管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增设备
          </el-button>
        </div>
      </template>
    </el-card>

    <el-card>
      <el-table :data="devices" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="设备名称" />
        <el-table-column prop="model" label="型号" />
        <el-table-column prop="location" label="位置" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'available' ? 'success' : 'danger'">
              {{ scope.row.status === 'available' ? '可用' : '不可用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button type="primary" link size="small" @click="handleEdit(scope.row)">
              编辑
            </el-button>
            <el-button type="danger" link size="small" @click="handleDelete(scope.row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="设备名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入设备名称" />
        </el-form-item>
        <el-form-item label="型号" prop="model">
          <el-input v-model="form.model" placeholder="请输入型号" />
        </el-form-item>
        <el-form-item label="位置" prop="location">
          <el-input v-model="form.location" placeholder="请输入放置位置" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="form.status">
            <el-radio value="available">可用</el-radio>
            <el-radio value="unavailable">不可用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const devices = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const submitting = ref(false)
const currentId = ref(null)

const form = reactive({
  name: '',
  model: '',
  location: '',
  status: 'available'
})

const rules = {
  name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }]
}

const dialogTitle = computed(() => (isEdit.value ? '编辑设备' : '新增设备'))

const getDevices = async () => {
  loading.value = true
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
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  currentId.value = null
  form.name = ''
  form.model = ''
  form.location = ''
  form.status = 'available'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentId.value = row.id
  form.name = row.name
  form.model = row.model || ''
  form.location = row.location || ''
  form.status = row.status
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除设备 "${row.name}" 吗？`,
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  )
    .then(async () => {
      try {
        await request.delete(`/devices/${row.id}`)
        ElMessage.success('删除成功')
        getDevices()
      } catch (error) {
        console.error('删除设备失败:', error)
      }
    })
    .catch(() => {})
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitting.value = true
  try {
    const data = {
      name: form.name,
      model: form.model || null,
      location: form.location || null,
      status: form.status
    }
    
    if (isEdit.value) {
      await request.put(`/devices/${currentId.value}`, data)
      ElMessage.success('更新成功')
    } else {
      await request.post('/devices', data)
      ElMessage.success('添加成功')
    }
    
    dialogVisible.value = false
    getDevices()
  } catch (error) {
    console.error('提交失败:', error)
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
</style>
