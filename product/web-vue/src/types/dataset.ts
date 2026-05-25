export interface DatasetInfo {
  id: string
  name: string
  source: 'builtin' | 'uploaded'
  formatting: 'alpaca' | 'sharegpt'
  file_name: string | null
  example_count: number | null
}

export interface LocalDatasetRequest {
  path: string
  formatting: 'alpaca' | 'sharegpt'
  name: string | null
}
