import axios, { type AxiosResponse } from 'axios'
import type { ApiResponse } from '@/types/api'

interface ApiError extends Error {
  code?: string
}

const http = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
})

// Interceptor unwraps ApiResponse — return type mismatch with Axios types is intentional
// eslint-disable-next-line @typescript-eslint/no-explicit-any
;(http.interceptors.response as any).use(
  (response: AxiosResponse): unknown => {
    const body = response.data as ApiResponse
    if (body.success === false || body.error) {
      const err = new Error(body.error?.message || 'Unknown error') as ApiError
      err.code = body.error?.code || 'UNKNOWN'
      return Promise.reject(err)
    }
    return body.data
  },
  (error) => {
    const detail: unknown = error.response?.data?.detail
    if (detail && typeof detail === 'object' && 'error' in detail) {
      const errDetail = (detail as { error: { message: string; code: string } }).error
      const err = new Error(errDetail.message) as ApiError
      err.code = errDetail.code
      return Promise.reject(err)
    }
    if (error.response?.status === 422) {
      const messages = Array.isArray(detail)
        ? detail.map((d: unknown) => {
            const item = d as { loc?: string[]; msg?: string }
            return `${item.loc?.join('.')}: ${item.msg}`
          }).join('; ')
        : JSON.stringify(detail)
      const err = new Error(messages || 'Validation error') as ApiError
      err.code = 'VALIDATION_ERROR'
      return Promise.reject(err)
    }
    return Promise.reject(error)
  },
)

const client = {
  get: <T = unknown>(url: string, config?: Record<string, unknown>): Promise<T> =>
    http.get(url, config) as Promise<T>,
  post: <T = unknown>(url: string, data?: unknown, config?: Record<string, unknown>): Promise<T> =>
    http.post(url, data, config) as Promise<T>,
  put: <T = unknown>(url: string, data?: unknown, config?: Record<string, unknown>): Promise<T> =>
    http.put(url, data, config) as Promise<T>,
  delete: <T = unknown>(url: string, config?: Record<string, unknown>): Promise<T> =>
    http.delete(url, config) as Promise<T>,
}

export default client
