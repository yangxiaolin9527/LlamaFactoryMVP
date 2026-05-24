import client from './client'
import type { CapabilityResponse } from '@/types/capabilities'

export function getCapabilities(): Promise<CapabilityResponse> {
  return client.get('/capabilities')
}
