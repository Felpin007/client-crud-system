const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

async function request(path, { method = 'GET', token, body } = {}) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message = data.error || 'Erro na requisicao';
    throw new Error(message);
  }

  return data;
}

export const api = {
  register: (payload) => request('/api/register', { method: 'POST', body: payload }),
  login: (payload) => request('/api/login', { method: 'POST', body: payload }),
  logout: (token) => request('/api/logout', { method: 'POST', token }),
  me: (token) => request('/api/me', { token }),
  listCurriculos: (token) => request('/api/curriculos', { token }),
  createCurriculo: (token, payload) => request('/api/curriculos', { method: 'POST', token, body: payload }),
  updateCurriculo: (token, id, payload) => request(`/api/curriculos/${id}`, { method: 'PUT', token, body: payload }),
  deleteCurriculo: (token, id) => request(`/api/curriculos/${id}`, { method: 'DELETE', token })
};
