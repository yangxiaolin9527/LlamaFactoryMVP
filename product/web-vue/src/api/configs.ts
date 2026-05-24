import client from './client'
import type { ConfigInfo, ConfigSaveRequest } from '@/types/config'

export function listConfigs(): Promise<ConfigInfo[]> {
  return client.get('/configs')
}

export function saveConfig(payload: ConfigSaveRequest): Promise<ConfigInfo> {
  return client.post('/configs', payload)
}

export function loadConfig(name: string): Promise<{ name: string; kind: string; payload: Record<string, unknown> }> {
  return client.get(`/configs/${name}`)
}
