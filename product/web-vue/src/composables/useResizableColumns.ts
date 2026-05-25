import { ref, computed } from 'vue'

interface ColDef {
  key?: string
  title?: string
  width?: number
  [k: string]: unknown
}

/**
 * Make table columns resizable by dragging the right edge of header cells.
 * Returns a computed columns array with resize handles injected via customHeaderCell.
 */
export function useResizableColumns(initialColumns: ColDef[]) {
  const widths = ref<Record<string, number>>({})
  for (const col of initialColumns) {
    if (col.key && col.width != null) {
      widths.value[col.key] = col.width as number
    }
  }

  let dragging: { key: string; startX: number; startWidth: number } | null = null

  function onHeaderMousedown(e: MouseEvent, key: string) {
    const target = e.currentTarget as HTMLElement
    const rect = target.getBoundingClientRect()
    // Only respond to clicks near the right border (resize handle zone)
    if (e.clientX < rect.right - 8) return
    e.preventDefault()
    dragging = { key, startX: e.clientX, startWidth: widths.value[key] ?? 100 }
    window.addEventListener('mousemove', onMouseMove)
    window.addEventListener('mouseup', onMouseUp)
    document.body.style.cursor = 'col-resize'
    document.body.style.userSelect = 'none'
  }

  function onMouseMove(e: MouseEvent) {
    if (!dragging) return
    const delta = e.clientX - dragging.startX
    widths.value[dragging.key] = Math.max(60, dragging.startWidth + delta)
  }

  function onMouseUp() {
    dragging = null
    window.removeEventListener('mousemove', onMouseMove)
    window.removeEventListener('mouseup', onMouseUp)
    document.body.style.cursor = ''
    document.body.style.userSelect = ''
  }

  const columns = computed(() =>
    initialColumns.map((col) => {
      const key = col.key as string | undefined
      if (!key) return col
      return {
        ...col,
        width: widths.value[key] ?? col.width,
        customHeaderCell: () => ({
          onMousedown: (e: MouseEvent) => onHeaderMousedown(e, key),
          style: { position: 'relative', userSelect: 'none', cursor: 'default' },
        }),
      }
    }),
  )

  const scrollX = computed(() => {
    let total = 0
    for (const col of columns.value) {
      total += (col.width as number) ?? 100
    }
    return total + 20 // slight padding
  })

  return { columns, scrollX }
}
