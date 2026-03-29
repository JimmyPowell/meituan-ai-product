import api from '.'
import type { RecommendResponse, RecommendItem } from '../types'

export const recommendApi = {
  get() {
    return api.post<RecommendResponse>('/recommend')
  },

  async streamFetch(
    token: string,
    onText: (text: string) => void,
    onResult: (items: RecommendItem[]) => void,
    onDone: () => void,
    onError: (err: string) => void,
  ) {
    const response = await fetch('/api/recommend/stream', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
    })

    if (!response.ok) {
      const err = await response.json()
      onError(err.detail || '推荐服务异常')
      return
    }

    const reader = response.body?.getReader()
    if (!reader) {
      onError('无法读取响应流')
      return
    }

    const decoder = new TextDecoder()
    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      const text = decoder.decode(value, { stream: true })
      const lines = text.split('\n')
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          if (data === '[DONE]') {
            onDone()
            return
          }
          if (data.startsWith('[ERROR]')) {
            onError(data.slice(8))
            return
          }
          if (data.startsWith('[RESULT]')) {
            // 结构化 JSON 推荐结果
            try {
              const items = JSON.parse(data.slice(8))
              onResult(items)
            } catch {
              onError('推荐结果解析失败')
            }
            continue
          }
          // 普通文本：summary 逐字推送
          onText(data)
        }
      }
    }
    onDone()
  },
}
