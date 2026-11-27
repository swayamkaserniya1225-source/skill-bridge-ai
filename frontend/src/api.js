const BASE = import.meta.env.VITE_API || '';

function uid() {
  let id = localStorage.getItem('sb_user_id');
  if (!id) { id = 'u-' + Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.setItem('sb_user_id', id); }
  return id;
}

async function call(path, opts = {}) {
  const res = await fetch(BASE + path, {
    ...opts,
    headers: { 'Content-Type': 'application/json', 'X-User-Id': uid(), ...(opts.headers || {}) },
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export const api = {
  userId: uid,
  manual: (text, skills) => call('/api/v1/profile/manual', { method: 'POST', body: JSON.stringify({ text, skills }) }),
  uploadResume: async (file) => {
    const fd = new FormData(); fd.append('file', file);
    const res = await fetch(BASE + '/api/v1/profile/resume', { method: 'POST', headers: { 'X-User-Id': uid() }, body: fd });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  searchCompanies: (q) => call(`/api/v1/companies?q=${encodeURIComponent(q)}`),
  analyze: (profile_id, company_id, company, role) => call('/api/v1/analyze', { method: 'POST', body: JSON.stringify({ profile_id, company_id, company, role }) }),
  recommend: (profile_id, company_id, company, role) => call('/api/v1/recommend', { method: 'POST', body: JSON.stringify({ profile_id, company_id, company, role }) }),
  whatif: (profile_id, company_id, company, role, add_skills) => call('/api/v1/whatif', { method: 'POST', body: JSON.stringify({ profile_id, company_id, company, role, add_skills }) }),
  chat: (payload) => call('/api/v1/chat', { method: 'POST', body: JSON.stringify(payload) }),
  report: (payload) => call('/api/v1/reports', { method: 'POST', body: JSON.stringify(payload) }),
  reportUrl: (id) => `${BASE}/api/v1/reports/${id}/download`,
};
