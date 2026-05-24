<script setup lang="ts">
import type { ArtifactInfo } from '@/types/job'
import { formatBytes } from '@/utils/format'
import { getArtifactUrl } from '@/api/jobs'

defineProps<{
  artifacts: ArtifactInfo[]
  taskId: string
}>()

function artifactUrl(taskId: string, name: string): string {
  return getArtifactUrl(taskId, name)
}
</script>

<template>
  <div v-if="artifacts.length === 0" style="color: #999; padding: 16px;">
    No artifacts available
  </div>
  <a-list
    v-else
    :data-source="artifacts"
    size="small"
    :bordered="false"
  >
    <template #renderItem="{ item }">
      <a-list-item>
        <a-list-item-meta :title="item.name" :description="formatBytes(item.size)">
          <template #avatar>
            <span style="font-size: 16px;">📄</span>
          </template>
        </a-list-item-meta>
        <template #actions>
          <a :href="artifactUrl(taskId, item.name)" target="_blank">
            <a-button size="small" type="link">Download</a-button>
          </a>
        </template>
      </a-list-item>
    </template>
  </a-list>
</template>
