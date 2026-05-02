<template>
  <div class="reservations-page">
    <el-card class="page-header-card">
      <template #header>
        <div class="card-header">
          <span>预约管理</span>
          <el-button type="primary" @click="getReservations">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>
    </el-card>

    <el-card>
      <el-table :data="reservations" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="user_name" label="预约人" width="120" />
        <el-table-column prop="device_name" label="设备名称" width="180" />
        <el-table-column prop="reservation_date" label="预约日期" width="140" />
        <el-table-column prop="time_slot" label="时段" width="140" />
        <el-table-column prop="purpose" label="用途" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="scope">
            <el-button
              v-if="scope.row.status !== 'cancelled'"
              type="danger"
              link
              size="small"
              @click="handleCancel(scope.row)"
            >
              取消
            </el-button>
            <span v-else class="text-gray">已取消</span>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-if="!loading && reservations.length === 0" description="暂无预约记录" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const reservations = ref([])
const loading = ref(false)

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    approved: 'success',
    cancelled: 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待审批',
    approved: '已通过',
    cancelled: '已取消'
  }
  return texts[status] || status
}

const getReservations = async () => {
  loading.value = true
  try {
    const res = await request.get('/reservations')
    if (Array.isArray(res)) {
      reservations.value = res.map(item => ({
        id: item.id || null,
        user_name: item.user_name || '未知用户',
        device_name: item.device_name || '未知设备',
        reservation_date: item.reservation_date || item.date || '',
        time_slot: item.time_slot || '',
        purpose: item.purpose || '',
        status: item.status || 'unknown'
      })).sort((a, b) => {
        const dateA = a.reservation_date ? new Date(a.reservation_date) : new Date(0)
        const dateB = b.reservation_date ? new Date(b.reservation_date) : new Date(0)
        return dateB - dateA
      })
    } else {
      reservations.value = []
    }
  } catch (error) {
    console.error('获取预约列表失败:', error)
    reservations.value = []
  } finally {
    loading.value = false
  }
}

const handleCancel = (row) => {
  ElMessageBox.confirm(
    `确定要取消 ${row.user_name} 预约的 ${row.device_name} 吗？`,
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  )
    .then(async () => {
      try {
        await request.post(`/reservations/${row.id}/cancel`)
        ElMessage.success('取消成功')
        getReservations()
      } catch (error) {
        console.error('取消预约失败:', error)
      }
    })
    .catch(() => {})
}

onMounted(() => {
  getReservations()
})
</script>

<style scoped>
.reservations-page {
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

.text-gray {
  color: #909399;
}
</style>
