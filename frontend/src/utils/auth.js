const TokenKey = 'lab_token'

export function getToken() {
  const token = localStorage.getItem(TokenKey)
  if (!token || token === 'null' || token === 'undefined' || token.trim() === '') {
    return null
  }
  return token
}

export function setToken(token) {
  if (token && token !== 'null' && token !== 'undefined' && token.trim() !== '') {
    return localStorage.setItem(TokenKey, token)
  }
  return null
}

export function removeToken() {
  return localStorage.removeItem(TokenKey)
}
