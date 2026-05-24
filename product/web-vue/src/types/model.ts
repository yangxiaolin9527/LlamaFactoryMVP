export interface ModelInfo {
  id: string
  name: string | null
  source: 'recommended' | 'local' | 'uploaded'
  template: string
  path: string | null
  description: string | null
}

export interface LocalModelRequest {
  path: string
  template: string
  name: string | null
}
