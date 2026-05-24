<script setup lang="ts">
import EvaluationForm from '@/components/evaluation/EvaluationForm.vue'
import EvaluationResultsTable from '@/components/evaluation/EvaluationResultsTable.vue'
</script>

<template>
  <a-card title="Evaluation Configuration" :bordered="false">
    <EvaluationForm />
  </a-card>
  <EvaluationResultsTable />
</template>
