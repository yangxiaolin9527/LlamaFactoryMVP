<script setup lang="ts">
import QuickActions from '@/components/dashboard/QuickActions.vue'
import StatusCards from '@/components/dashboard/StatusCards.vue'
import JobTable from '@/components/dashboard/JobTable.vue'
</script>

<template>
  <div>
    <QuickActions />
    <StatusCards />
    <a-card title="Jobs" :bordered="false">
      <JobTable />
    </a-card>
  </div>
</template>
