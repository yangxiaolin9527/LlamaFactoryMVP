<script setup lang="ts">
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'
import type { MetricPoint } from '@/types/job'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler)

const props = defineProps<{
  points: MetricPoint[]
}>()

const lossPoints = computed(() => props.points.filter(p => p.loss != null && p.step != null))

const hasEvalLoss = computed(() => props.points.some(p => p.eval_loss != null))

const chartData = computed(() => ({
  labels: lossPoints.value.map(p => String(p.step)),
  datasets: [
    {
      label: 'Loss',
      data: lossPoints.value.map(p => p.loss),
      borderColor: '#1677ff',
      backgroundColor: 'rgba(22, 119, 255, 0.08)',
      fill: true,
      tension: 0.3,
      pointRadius: 1,
      pointHitRadius: 8,
    },
    ...(hasEvalLoss.value
      ? [
          {
            label: 'Eval Loss',
            data: props.points.filter(p => p.eval_loss != null).map(p => p.eval_loss),
            borderColor: '#fa8c16',
            borderDash: [5, 3],
            fill: false,
            tension: 0.3,
            pointRadius: 1,
            pointHitRadius: 8,
          },
        ]
      : []),
  ],
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  animation: false as const,
  scales: {
    x: {
      type: 'linear' as const,
      title: { display: true, text: 'Step' },
      ticks: { maxTicksLimit: 10 },
    },
    y: {
      title: { display: true, text: 'Loss' },
    },
  },
  plugins: {
    legend: { position: 'top' as const },
  },
  interaction: {
    intersect: false,
    mode: 'nearest' as const,
  },
}
</script>

<template>
  <div style="height: 260px;">
    <div v-if="lossPoints.length === 0" style="display: flex; align-items: center; justify-content: center; height: 100%; color: #999;">
      No loss data available yet
    </div>
    <Line v-else :data="chartData" :options="chartOptions" />
  </div>
</template>
