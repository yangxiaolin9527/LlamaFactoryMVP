export interface ConfigInfo {
  name: string
  kind: string
}

export interface ConfigSaveRequest {
  name: string
  kind: 'training' | 'evaluation' | 'export' | 'chat'
  payload: Record<string, unknown>
}
