import { useEffect, useMemo, useRef, useState } from 'react'
import { api } from './api.js'
import { Md } from './md.jsx'
import './chat.css'

const now = () => new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })

const ROLES = ['Data Scientist', 'Software Engineer', 'Backend Engineer', 'Frontend Engineer', 'Data Analyst', 'DevOps Engineer', 'ML Engineer']

function Donut({ value }) {
  const r = 54, c = 2 * Math.PI * r
  const [v, setV] = useState(0)
  useEffect(() => {
    const t = setTimeout(() => setV(value), 80)
    return () => clearTimeout(t)
  }, [value])
  const color = v >= 70 ? '#22c55e' : v >= 40 ? '#f59e0b' : '#ef4444'
  return (
    <div className="donut-wrap">
      <svg viewBox="0 0 140 140" className="donut">
        <circle cx="70" cy="70" r={r} fill="none" stroke="#1e293b" strokeWidth="14" />
        <circle cx="70" cy="70" r={r} fill="none" stroke={color} strokeWidth="14"
          strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c - (c * v) / 100}
          style={{ transition: 'stroke-dashoffset 1s ease, stroke .5s' }} transform="rotate(-90 70 70)" />
      </svg>
      <div className="donut-label"><b>{v}%</b><span>ready</span></div>
    </div>
  )
}

function Bar({ pct, color }) {
  const [w, setW] = useState(0)
  useEffect(() => { const t = setTimeout(() => setW(pct), 60); return () => clearTimeout(t) }, [pct])
  return <div className="bar"><div className="bar-fill" style={{ width: `${Math.min(100, w)}%`, background: color }} /></div>
}

export default function App() {
  const [tab, setTab] = useState('profile')
  const [text, setText] = useState('I know Python, SQL, Pandas and React. Built dashboards and REST APIs with Docker.')
  const [role, setRole] = useState('Data Scientist')
  const [company, setCompany] = useState('Infosys')
  const [suggest, setSuggest] = useState([])
  const [showSug, setShowSug] = useState(false)
  const [profile, setProfile] = useState(null)
  const [skillsEdit, setSkillsEdit] = useState([])
  const [analysis, setAnalysis] = useState(null)
  const [recs, setRecs] = useState(null)
  const [chat, setChat] = useState([])
  const [msg, setMsg] = useState('Why should I learn my top missing skill first?')
  const [whatif, setWhatif] = useState(null)
  const [whatifSkill, setWhatifSkill] = useState('')
  const [err, setErr] = useState('')
  const [loading, setLoading] = useState(false)
  const [typing, setTyping] = useState(false)
  const [copied, setCopied] = useState(-1)
  const chatEnd = useRef(null)

  useEffect(() => { chatEnd.current?.scrollIntoView({ behavior: 'smooth' }) }, [chat, typing])

  useEffect(() => {
    const t = setTimeout(async () => {
      if (company.trim().length < 2) return
      try { const r = await api.searchCompanies(company.trim()); setSuggest(r.companies || []) }
      catch { /* ignore */ }
    }, 300)
    return () => clearTimeout(t)
  }, [company])

  const run = async (fn) => {
    setErr(''); setLoading(true)
    try { await fn() } catch (e) { setErr(String(e.message || e).slice(0, 600)) }
    finally { setLoading(false) }
  }

  const saveProfile = () => run(async () => {
    const p = await api.manual(text, [])
    setProfile(p); setSkillsEdit(p.skills || [])
    setTab('analyze')
    await analyzeAll(p.profile_id)
  })

  const upload = (f) => run(async () => {
    if (!f) return
    const p = await api.uploadResume(f)
    setProfile(p); setSkillsEdit(p.skills || []); setText(`Resume uploaded: ${f.name}`)
    setTab('analyze')
    await analyzeAll(p.profile_id)
  })

  const analyzeAll = async (pid) => {
    const id = pid || profile?.profile_id
    if (!id) return
    const a = await api.analyze(id, null, company, role)
    setAnalysis(a)
    const r = await api.recommend(id, null, company, role)
    setRecs(r)
    if (r.recommendations?.[0]) setWhatifSkill(r.recommendations[0].skill)
  }

  const refresh = () => run(() => analyzeAll())

  const removeSkill = (s) => setSkillsEdit(skillsEdit.filter(x => x !== s))

  const sendChat = (preset) => run(async () => {
    const q = (preset ?? msg).trim()
    if (!q || !profile) return
    setMsg(''); setTyping(true)
    const t = now()
    setChat(c => [...c, { q, a: '', shown: 0, t }])
    try {
      const r = await api.chat({ profile_id: profile.profile_id, company, role, message: q })
      const full = r.answer || '(empty reply — try again)'
      const words = full.split(/(\s+)/)
      let n = 0
      await new Promise(done => {
        const timer = setInterval(() => {
          n += 3
          const shown = words.slice(0, n).join('')
          setChat(c => c.map((m, i) => (i === c.length - 1 ? { ...m, a: full, shown: shown.length } : m)))
          if (n >= words.length) { clearInterval(timer); done() }
        }, 24)
      })
      setChat(c => c.map((m, i) => (i === c.length - 1 ? { ...m, a: full, shown: full.length } : m)))
    } finally { setTyping(false) }
  })

  const copyAns = async (i, text) => {
    try { await navigator.clipboard.writeText(text) } catch { /* ignore */ }
    setCopied(i); setTimeout(() => setCopied(-1), 1500)
  }

  const doWhatif = (skill) => run(async () => {
    if (!profile || !skill) return
    const w = await api.whatif(profile.profile_id, null, company, role, [skill])
    setWhatif({ skill, ...w })
  })

  const pdf = (type) => run(async () => {
    if (!profile) return
    const r = await api.report({ profile_id: profile.profile_id, type, company, role })
    window.open(api.reportUrl(r.report_id), '_blank')
  })

  const stats = useMemo(() => {
    if (!analysis) return null
    return {
      have: analysis.gap.have.length, partial: analysis.gap.partial.length,
      missing: analysis.gap.missing.length, score: analysis.readiness.score,
    }
  }, [analysis])

  return (
    <div className="app">
      <nav className="nav">
        <div className="nav-inner">
          <div className="logo"><span className="logo-dot" />Skill Bridge <em>AI</em></div>
          <div className="tabs">
            {['profile', 'analyze', 'roadmap', 'mentor'].map(t => (
              <button key={t} className={tab === t ? 'tab active' : 'tab'} onClick={() => setTab(t)}>{t}</button>
            ))}
          </div>
          <div className="uid" title="Your isolated multi-user id">{api.userId().slice(0, 10)}…</div>
        </div>
      </nav>

      <header className="hero">
        <div className="hero-bg" />
        <div className="hero-inner">
          <div>
            <h1>Close the gap between <span>your skills</span> and your dream role.</h1>
            <p>Live gap analysis, ranked learning plan, what-if simulator, grounded AI mentor and PDF reports — one server, many users, each isolated.</p>
            <div className="hero-cta">
              <button className="btn primary" onClick={() => setTab('profile')}>Start analysis →</button>
              <button className="btn ghost" onClick={() => run(() => analyzeAll())} disabled={!profile || loading}>{loading ? 'Working…' : 'Re-run analysis'}</button>
            </div>
            {stats && (
              <div className="hero-stats">
                <div><b>{stats.score}%</b><span>readiness</span></div>
                <div><b>{stats.have}</b><span>have</span></div>
                <div><b>{stats.missing}</b><span>missing</span></div>
                <div><b>{analysis?.salary?.avg ? (analysis.salary.avg / 100000).toFixed(1) + ' LPA' : '—'}</b><span>avg salary*</span></div>
              </div>
            )}
          </div>
          <div className="hero-card">
            {analysis ? <Donut value={analysis.readiness.score} /> : <Donut value={12} />}
            <div className="hero-card-sub">{analysis ? `${role} @ ${company} · ${analysis.readiness.model}` : 'Your readiness ring appears here'}</div>
          </div>
        </div>
      </header>

      {err && <div className="toast err" onClick={() => setErr('')}>{err} <small>(click to dismiss)</small></div>}

      <main className="wrap">
        {tab === 'profile' && (
          <section className="grid2">
            <div className="card">
              <h2>1 · Your profile</h2>
              <label>Describe your skills</label>
              <textarea rows="4" value={text} onChange={e => setText(e.target.value)} placeholder="e.g. Python, SQL, React, Docker…" />
              <div className="row">
                <div className="field"><label>Target role</label>
                  <select value={role} onChange={e => setRole(e.target.value)}>{ROLES.map(r => <option key={r}>{r}</option>)}</select>
                </div>
                <div className="field grow"><label>Company</label>
                  <input value={company} onChange={e => { setCompany(e.target.value); setShowSug(true) }} onBlur={() => setTimeout(() => setShowSug(false), 150)} placeholder="Start typing…" autoComplete="off" />
                  {showSug && suggest.length > 0 && (
                    <div className="suggest">{suggest.slice(0, 7).map(c => (
                      <div key={c.id} onMouseDown={() => { setCompany(c.name); setShowSug(false) }}>{c.name}</div>
                    ))}</div>
                  )}
                </div>
              </div>
              <div className="row">
                <button className="btn primary" disabled={loading} onClick={saveProfile}>{loading ? 'Analyzing…' : 'Save & analyze ⚡'}</button>
                <label className="upload">📎 Resume<input type="file" accept=".pdf,.docx" hidden onChange={e => upload(e.target.files[0])} /></label>
              </div>
              <small>PDF/DOCX ≤ 5MB · baseline data labelled · multi-user isolated</small>
            </div>
            <div className="card">
              <h2>Detected skills</h2>
              {!profile && <div className="empty">No profile yet — save your skills or upload a resume. Chips become editable here.</div>}
              <div className="chips">{skillsEdit.map(s => (
                <span key={s} className="chip">{s}<i onClick={() => removeSkill(s)}>×</i></span>
              ))}</div>
              {profile && <small>{profile.profile_id} · edit chips, then re-run analysis from the hero button.</small>}
              <h3 style={{ marginTop: 16 }}>How it works</h3>
              <ol className="steps"><li>Save skills →</li><li>Analyze gap →</li><li>Follow roadmap →</li><li>Ask mentor →</li><li>Export PDF</li></ol>
            </div>
          </section>
        )}

        {tab === 'analyze' && (
          <section>
            {!analysis && <div className="card empty">Run step 1 first — your live gap breakdown will render here with animated demand bars.</div>}
            {analysis && (
              <>
                <div className="grid3">
                  <div className="card"><h3>Readiness</h3><Donut value={analysis.readiness.score} />
                    <small>{analysis.readiness.model} · {analysis.source} · {analysis.updated_on} {analysis.low_confidence && '· ⚠ low confidence (baseline)'}</small></div>
                  <div className="card"><h3>Salary (approx*)</h3>
                    <div className="salary">{analysis.salary.avg ? (analysis.salary.avg / 100000).toFixed(1) + ' LPA' : 'n/a'}</div>
                    <small>n={analysis.salary.n} · {analysis.salary.source} · range {(analysis.salary.min / 100000).toFixed(1)}–{(analysis.salary.max / 100000).toFixed(1)} LPA</small>
                    <div style={{ marginTop: 8 }}><button className="btn ghost" onClick={refresh} disabled={loading}>↻ Refresh</button></div></div>
                  <div className="card"><h3>Coverage</h3>
                    <div>Have <b>{analysis.gap.have.length}</b> · Partial <b>{analysis.gap.partial.length}</b> · Missing <b>{analysis.gap.missing.length}</b></div>
                    <Bar pct={analysis.readiness.score} color="#22c55e" />
                    <small>importance-weighted share of required skills</small></div>
                </div>
                <div className="card">
                  <h2>Skill demand @ {company}</h2>
                  {[...analysis.gap.have.map(s => ({ ...s, st: 'have' })), ...analysis.gap.partial.map(s => ({ ...s, st: 'partial' })), ...analysis.gap.missing.map(s => ({ ...s, st: 'missing' }))].map(s => (
                    <div key={s.skill} className="skillrow">
                      <span className={`dot ${s.st}`} />
                      <b>{s.skill}</b>
                      <div style={{ flex: 1 }}><Bar pct={s.share_pct} color={s.st === 'have' ? '#22c55e' : s.st === 'partial' ? '#f59e0b' : '#ef4444'} /></div>
                      <span className="pct">{s.share_pct}%</span>
                      <span className={`tag ${s.st}`}>{s.st}</span>
                    </div>
                  ))}
                </div>
              </>
            )}
          </section>
        )}

        {tab === 'roadmap' && (
          <section>
            {!recs && <div className="card empty">Analyze first — your ranked plan with effort, fit and week-by-week timeline appears here.</div>}
            {recs && (
              <>
                <div className="card">
                  <h2>What-if simulator 🧪</h2>
                  <div className="row">
                    <select value={whatifSkill} onChange={e => setWhatifSkill(e.target.value)}>
                      {recs.recommendations.slice(0, 8).map(r => <option key={r.skill}>{r.skill}</option>)}
                    </select>
                    <button className="btn primary" onClick={() => doWhatif(whatifSkill)} disabled={loading}>Simulate +{whatifSkill}</button>
                    {whatif && <span className="delta">📈 {whatif.old_score}% → <b>{whatif.new_score}%</b> (Δ +{whatif.delta})</span>}
                  </div>
                </div>
                <div className="grid2">
                  {recs.recommendations.slice(0, 6).map((r, i) => (
                    <div key={r.skill} className="card rec">
                      <div className="rec-top"><span className="rank">#{i + 1}</span><b>{r.skill}</b><span className="score">{r.score}</span></div>
                      <Bar pct={Math.min(100, r.score * 2)} color="#6366f1" />
                      <small>demand {r.share_pct}% · fit {r.fit} · +{r.gap_impact} readiness · ~{r.effort_hours}h</small>
                      <p>{r.reason}</p>
                      <div className="row">{r.resources.map(res => <a key={res.url} href={res.url} target="_blank" rel="noreferrer" className="link">📚 {res.title}</a>)}</div>
                      <div className="row"><button className="btn ghost" onClick={() => doWhatif(r.skill)}>What-if +{r.skill}</button></div>
                    </div>
                  ))}
                </div>
                <div className="card">
                  <h2>Combined path: basics first → job-ready 🗺</h2>
                  {!recs.learning_path && <small>Ordered after analysis.</small>}
                  {recs.learning_path && (
                    <>
                      <p><small>{recs.learning_path.note} Track: {recs.learning_path.track.join(' → ')}</small></p>
                      {recs.learning_path.phases.map(ph => (
                        <div key={ph.phase} style={{ marginBottom: 10 }}>
                          <b>{ph.phase}</b>
                          <div className="timeline" style={{ marginTop: 6 }}>
                            {ph.steps.map((s, i) => (
                              <div key={s.skill} className="t-item">
                                <span>step {i + 1} · ~{s.hours}h</span><b>{s.skill}</b>
                                <small>{s.needs_first.length ? `needs first: ${s.needs_first.join(', ')}` : 'ready to start'} · {s.reason}</small>
                              </div>
                            ))}
                          </div>
                        </div>
                      ))}
                    </>
                  )}
                </div>
                <div className="card">
                  <h2>Week-by-week plan</h2>
                  <div className="timeline">{recs.plan.map(p => (
                    <div key={p.weeks} className="t-item"><span>{p.weeks}</span><b>{p.skill}</b><small>{p.hours}h</small></div>
                  ))}</div>
                  <div className="row" style={{ marginTop: 12 }}>
                    <button className="btn primary" onClick={() => pdf('skill-gap')}>⬇ Skill-gap PDF</button>
                    <button className="btn ghost" onClick={() => pdf('roadmap')}>⬇ Roadmap PDF</button>
                    <button className="btn ghost" onClick={() => pdf('company')}>⬇ Company PDF</button>
                  </div>
                </div>
              </>
            )}
          </section>
        )}

        {tab === 'mentor' && (
          <section className="card chat-card">
            <div className="chat-head">
              <div className="avatar bot-av">SB</div>
              <div><b>Career Mentor</b><span className="online"><i />online · knows your gap data</span></div>
            </div>
            {!profile && <div className="empty">Create a profile first so the mentor can reason over real numbers, not guesses.</div>}
            <div className="chat">
              {chat.length === 0 && (
                <>
                  <div className="empty">Ask anything — study order, hours, jobs, companies, future skills. Try one:</div>
                  <div className="chips">
                    {['Where do I start as a beginner?', 'Compare ML vs web dev for future jobs', 'I can study 2 hours daily — make my plan', 'Which simple job can I get first?'].map(q => (
                      <button key={q} className="chip-btn" disabled={!profile || loading} onClick={() => sendChat(q)}>{q}</button>
                    ))}
                  </div>
                </>
              )}
              {chat.map((c, i) => (
                <div key={i} className="turn">
                  <div className="msg-row user-row"><div className="avatar user-av">You</div>
                    <div><div className="bubble user">{c.q}</div><div className="stamp">{c.t}</div></div>
                  </div>
                  <div className="msg-row"><div className="avatar bot-av sm">SB</div>
                    <div style={{ flex: 1 }}>
                      <div className="bubble bot">{c.a ? <Md text={c.a.slice(0, c.shown || c.a.length)} /> : '…'}</div>
                      <div className="stamp">{c.t} · <span className="copy" onClick={() => copyAns(i, c.a)}>{copied === i ? 'copied ✓' : 'copy'}</span></div>
                    </div>
                  </div>
                </div>
              ))}
              {typing && chat[chat.length - 1]?.a === '' && <div className="bubble bot typing"><span /><span /><span /></div>}
              <div ref={chatEnd} />
            </div>
            <div className="row">
              <input className="grow" value={msg} onChange={e => setMsg(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendChat() } }} placeholder="Message your mentor…" aria-label="chat message" />
              <button className="btn primary" onClick={() => sendChat()} disabled={loading || !profile || !msg.trim()}>Send ➤</button>
            </div>
          </section>
        )}
      </main>
      <footer>* Figures approximate baselines until Adzuna keys configured · footer stamped on every PDF · multi-user isolated</footer>
      {loading && <div className="loader"><div className="spinner" /></div>}
    </div>
  )
}
