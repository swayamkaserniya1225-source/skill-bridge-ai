// Tiny dependency-free markdown renderer for chat bubbles.
import React from 'react'

function esc(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

function inline(s) {
  let h = esc(s)
  h = h.replace(/`([^`]+)`/g, '<code>$1</code>')
  h = h.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  h = h.replace(/(^|\W)\*([^*\n]+)\*/g, '$1<em>$2</em>')
  h = h.replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>')
  return h
}

function Table({ rows }) {
  const head = rows[0].split('|').map(c => c.trim()).filter(Boolean)
  const body = rows.slice(2).map(r => r.split('|').map(c => c.trim()).filter(Boolean))
  return (
    <div className="md-table-wrap">
      <table className="md-table">
        <thead><tr>{head.map((c, i) => <th key={i} dangerouslySetInnerHTML={{ __html: inline(c) }} />)}</tr></thead>
        <tbody>{body.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j} dangerouslySetInnerHTML={{ __html: inline(c) }} />)}</tr>)}</tbody>
      </table>
    </div>
  )
}

export function Md({ text }) {
  const lines = String(text || '').split('\n')
  const out = []
  let i = 0, key = 0
  while (i < lines.length) {
    const line = lines[i]
    if (/^```/.test(line)) {
      const buf = []
      i++
      while (i < lines.length && !/^```/.test(lines[i])) { buf.push(lines[i]); i++ }
      i++
      out.push(<pre key={key++} className="md-code">{buf.join('\n')}</pre>)
      continue
    }
    if (/^\|.*\|\s*$/.test(line) && i + 1 < lines.length && /^\|?[\s\-:|]+\|?\s*$/.test(lines[i + 1])) {
      const buf = [line, lines[i + 1]]
      i += 2
      while (i < lines.length && /^\|.*\|\s*$/.test(lines[i])) { buf.push(lines[i]); i++ }
      out.push(<Table key={key++} rows={buf} />)
      continue
    }
    const h = /^(#{1,3})\s+(.*)/.exec(line)
    if (h) {
      const Tag = `h${h[1].length + 2}`
      out.push(<Tag key={key++} className="md-h" dangerouslySetInnerHTML={{ __html: inline(h[2]) }} />)
      i++
      continue
    }
    const li = /^(\s*[-*]|\s*\d+[.)])\s+(.*)/.exec(line)
    if (li) {
      const buf = []
      while (i < lines.length) {
        const m = /^(\s*[-*]|\s*\d+[.)])\s+(.*)/.exec(lines[i])
        if (!m) break
        buf.push(m[2]); i++
      }
      out.push(<ul key={key++} className="md-ul">{buf.map((b, j) => <li key={j} dangerouslySetInnerHTML={{ __html: inline(b) }} />)}</ul>)
      continue
    }
    if (!line.trim()) { i++; continue }
    out.push(<p key={key++} className="md-p" dangerouslySetInnerHTML={{ __html: inline(line) }} />)
    i++
  }
  return <div className="md">{out}</div>
}
