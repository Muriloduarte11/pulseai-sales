const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function api(path, options = {}) {
  const token = localStorage.getItem('token')
  const headers = { ...(options.headers || {}) }
  if (!(options.body instanceof FormData)) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(`${API_URL}${path}`, { ...options, headers })
  if (response.status === 401) {
    localStorage.removeItem('token')
    window.location.reload()
  }
  if (!response.ok) {
    let message = 'Não foi possível concluir a operação.'
    try { message = (await response.json()).detail || message } catch {}
    throw new Error(message)
  }
  if (response.status === 204) return null
  const type = response.headers.get('content-type') || ''
  return type.includes('application/json') ? response.json() : response.blob()
}

export async function login(email, password) {
  const form = new URLSearchParams({ username: email, password })
  const response = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: form
  })
  if (!response.ok) throw new Error('E-mail ou senha inválidos.')
  const data = await response.json()
  localStorage.setItem('token', data.access_token)
  return data
}

export { API_URL }
