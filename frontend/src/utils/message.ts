import type { MessageApi } from 'naive-ui'

let api: MessageApi | null = null

export function setMessageApi(messageApi: MessageApi | null) {
  api = messageApi
}

export function toastSuccess(content: string) {
  api?.success(content, { duration: 3000 })
}

export function toastError(content: string) {
  api?.error(content, { duration: 4000 })
}

export function toastInfo(content: string) {
  api?.info(content, { duration: 3000 })
}

export function toastLoading(content: string) {
  return api?.loading(content, { duration: 3000 })
}