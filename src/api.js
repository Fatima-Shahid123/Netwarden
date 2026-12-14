// Plain fetch with RELATIVE URLs. No secrets and no crypto in the frontend.
// The login cookie is HttpOnly, so JavaScript never sees it; the browser sends it for us.
const BASE = '/api/v1'

function describeError(error) {
  if (!error) return 'Request failed'
  let msg = error.message || 'Request failed'
  if (Array.isArray(error.details) && error.details.length) {
    const parts = error.details.map((d) =>
      typeof d === 'string' ? d : d.msg || d.message || JSON.stringify(d)
    )
    msg += ': ' + parts.join('; ')
  }
  return msg
}

export async function api(path, { method = 'GET', body } = {}) {
  const options = { method, credentials: 'same-origin', headers: {} }
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(body)
  }
  let res
  try {
    res = await fetch(BASE + path, options)
  } catch (e) {
    const err = new Error('Cannot reach the server')
    err.status = 0
    throw err
  }
  let json = null
  try {
    json = await res.json()
  } catch (e) {
    /* not JSON */
  }
  if (!res.ok || !json || json.success === false) {
    const err = new Error(describeError(json && json.error))
    err.status = res.status
    throw err
  }
  return json.data
}
