import { useEffect, useState } from 'react'
import { FileUp, ShieldCheck, AlertTriangle, FileText, RefreshCw, CheckCircle2, Clock3, Search, Pencil, X } from 'lucide-react'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const money = (v, c='INR') => v == null ? '—' : new Intl.NumberFormat('en-IN',{style:'currency',currency:c,maximumFractionDigits:2}).format(v)
const pretty = s => (s || '').replaceAll('_',' ').toLowerCase().replace(/\b\w/g, x=>x.toUpperCase())

export default function App(){
  const [invoices,setInvoices]=useState([])
  const [selected,setSelected]=useState(null)
  const [file,setFile]=useState(null)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [query,setQuery]=useState('')
  const [note,setNote]=useState('')
  const [edit,setEdit]=useState(false)
  const [form,setForm]=useState({})
  const load=async()=>{
    try{const r=await fetch(`${API}/api/invoices`); if(!r.ok) throw new Error('API unavailable'); setInvoices(await r.json())}
    catch(e){setError('Cannot connect to the backend. Start FastAPI on port 8000.')}
  }
  useEffect(()=>{load()},[])
  const choose=async id=>{
    const r=await fetch(`${API}/api/invoices/${id}`); const d=await r.json()
    setSelected(d); setForm({...d}); setNote(d.review_note||''); setEdit(false)
  }
  const upload=async e=>{
    e.preventDefault(); if(!file)return
    setBusy(true);setError('')
    try{
      const body=new FormData();body.append('file',file)
      const r=await fetch(`${API}/api/invoices`,{method:'POST',body})
      const d=await r.json();if(!r.ok)throw new Error(d.detail||'Upload failed')
      await load();setFile(null);await choose(d.id)
    }catch(err){setError(err.message)}finally{setBusy(false)}
  }
  const review=async decision=>{
    const r=await fetch(`${API}/api/invoices/${selected.id}/review`,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({decision,note})})
    const d=await r.json();if(!r.ok){setError(d.detail||'Review failed');return}
    setSelected(d);await load()
  }
  const save=async()=>{
    const payload={...form,line_items:form.line_items||[],subtotal:form.subtotal===''?null:Number(form.subtotal),tax:form.tax===''?null:Number(form.tax),total:form.total===''?null:Number(form.total)}
    const r=await fetch(`${API}/api/invoices/${selected.id}`,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})
    const d=await r.json();if(!r.ok){setError(d.detail||'Save failed');return}
    setSelected(d);setForm({...d});setEdit(false);await load()
  }
  const filtered=invoices.filter(x=>`${x.vendor} ${x.invoice_number} ${x.filename}`.toLowerCase().includes(query.toLowerCase()))
  const needs=invoices.filter(x=>['NEEDS_REVIEW'].includes(x.status)).length
  const approved=invoices.filter(x=>x.status==='APPROVED_BY_CLERK').length
  return <div className="app">
    <header className="topbar"><div className="brand"><div className="brand-icon"><ShieldCheck size={22}/></div><div><b>InvoiceGuard</b><small>AI invoice verification</small></div></div><div className="top-right"><span className="live-dot"/> Local workspace <span className="avatar">PK</span></div></header>
    <main>
      <section className="welcome"><div><p className="eyebrow">ACCOUNTS PAYABLE WORKSPACE</p><h1>Invoice review dashboard</h1><p className="muted">Extract, validate and review supplier invoices before payment.</p></div><div className="today">Human approval required for every invoice</div></section>
      <section className="stats">
        <div className="stat"><span>Total invoices</span><strong>{invoices.length}</strong><FileText/></div>
        <div className="stat warning-stat"><span>Needs review</span><strong>{needs}</strong><AlertTriangle/></div>
        <div className="stat success-stat"><span>Clerk approved</span><strong>{approved}</strong><CheckCircle2/></div>
      </section>
      {error&&<div className="error"><AlertTriangle size={17}/>{error}<button onClick={()=>setError('')}><X size={16}/></button></div>}
      <section className="workspace">
        <div className="left-panel">
          <div className="panel-heading"><div><h2>Upload invoice</h2><p className="muted">PDF, JPG or PNG · up to 10 MB</p></div><FileUp/></div>
          <form className="dropzone" onSubmit={upload}>
            <input id="invoice-file" type="file" accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/png,image/jpeg" onChange={e=>setFile(e.target.files[0])}/>
            <label htmlFor="invoice-file"><FileUp size={28}/><b>{file?file.name:'Choose an invoice file'}</b><span>{file?'Ready to process':'Select a PDF or image from your device'}</span></label>
            <button className="primary full" disabled={!file||busy}>{busy?<><RefreshCw className="spin" size={16}/> Processing…</>: 'Extract and verify invoice'}</button>
          </form>
          <div className="list-heading"><div><h2>Recent invoices</h2><p className="muted">{invoices.length} uploaded documents</p></div><button className="icon-btn" onClick={load} title="Refresh"><RefreshCw size={17}/></button></div>
          <div className="search"><Search size={16}/><input placeholder="Search vendor or invoice…" value={query} onChange={e=>setQuery(e.target.value)}/></div>
          <div className="invoice-list">
            {filtered.map(x=><button key={x.id} className={`invoice-row ${selected?.id===x.id?'active':''}`} onClick={()=>choose(x.id)}>
              <div className="file-icon"><FileText size={19}/></div><div className="row-main"><b>{x.vendor||'Unknown vendor'}</b><span>{x.invoice_number||x.filename}</span></div>
              <div className="row-end"><b>{money(x.total,x.currency)}</b><Status status={x.status}/></div>
            </button>)}
            {!filtered.length&&<div className="empty">No invoices yet. Upload one to get started.</div>}
          </div>
        </div>
        <div className="detail-panel">
          {!selected?<div className="empty-detail"><div className="empty-graphic"><FileText size={34}/></div><h2>Select an invoice</h2><p>Upload a document or select an invoice from the list to inspect its extracted data and verification results.</p></div>:
          <>
            <div className="detail-head"><div><p className="eyebrow">INVOICE #{selected.id}</p><h2>{selected.vendor||'Unknown vendor'}</h2><p className="muted">{selected.filename}</p></div><Status status={selected.status}/></div>
            <div className="notice"><AlertTriangle size={18}/><div><b>Clerk verification required</b><span>AI extraction is a suggestion. Check the original document before recording a decision.</span></div></div>
            <div className="section-title"><h3>Extracted information</h3><button className="text-btn" onClick={()=>{setEdit(!edit);setForm({...selected})}}><Pencil size={15}/>{edit?'Cancel editing':'Edit fields'}</button></div>
            <div className="field-grid">
              <Field label="Vendor" value={form.vendor} edit={edit} onChange={v=>setForm({...form,vendor:v})}/>
              <Field label="Invoice number" value={form.invoice_number} edit={edit} onChange={v=>setForm({...form,invoice_number:v})}/>
              <Field label="Invoice date" value={form.invoice_date} edit={edit} onChange={v=>setForm({...form,invoice_date:v})}/>
              <Field label="Due date" value={form.due_date} edit={edit} onChange={v=>setForm({...form,due_date:v})}/>
              <Field label="Subtotal" value={form.subtotal} edit={edit} type="number" onChange={v=>setForm({...form,subtotal:v})}/>
              <Field label="Tax" value={form.tax} edit={edit} type="number" onChange={v=>setForm({...form,tax:v})}/>
              <Field label="Total" value={form.total} edit={edit} type="number" onChange={v=>setForm({...form,total:v})}/>
              <Field label="Currency" value={form.currency} edit={edit} onChange={v=>setForm({...form,currency:v})}/>
            </div>
            {edit&&<button className="primary save-btn" onClick={save}>Save corrections and recheck</button>}
            <div className="section-title"><h3>Line items</h3><span className="muted">{(selected.line_items||[]).length} items</span></div>
            <div className="table-wrap"><table><thead><tr><th>Description</th><th>Qty</th><th>Unit price</th><th>Amount</th></tr></thead><tbody>
              {(edit?(form.line_items||[]):(selected.line_items||[])).map((it,i)=><tr key={i}><td>{edit?<input className="table-input" value={it.description||''} onChange={e=>setForm({...form,line_items:form.line_items.map((x,j)=>j===i?{...x,description:e.target.value}:x)})}/>:it.description||'—'}</td><td>{edit?<input className="table-input small-input" type="number" value={it.quantity??''} onChange={e=>setForm({...form,line_items:form.line_items.map((x,j)=>j===i?{...x,quantity:e.target.value===''?null:Number(e.target.value)}:x)})}/>:it.quantity??'—'}</td><td>{edit?<input className="table-input small-input" type="number" value={it.unit_price??''} onChange={e=>setForm({...form,line_items:form.line_items.map((x,j)=>j===i?{...x,unit_price:e.target.value===''?null:Number(e.target.value)}:x)})}/>:money(it.unit_price,selected.currency)}</td><td>{edit?<input className="table-input small-input" type="number" value={it.amount??''} onChange={e=>setForm({...form,line_items:form.line_items.map((x,j)=>j===i?{...x,amount:e.target.value===''?null:Number(e.target.value)}:x)})}/>:money(it.amount,selected.currency)}</td></tr>)}
              {!(edit?form.line_items:selected.line_items)?.length&&<tr><td colSpan="4" className="no-data">No line items extracted. Check the original invoice.</td></tr>}
            </tbody></table></div>
            <div className="section-title"><h3>Verification checks</h3><span className="muted">Automated checks, not payment approval</span></div>
            <div className="checks">
              {(selected.warnings||[]).length?selected.warnings.map((w,i)=><div className="check warning-check" key={i}><AlertTriangle size={17}/><span>{w}</span></div>):<div className="check good-check"><CheckCircle2 size={17}/><span>No automated validation warnings. Human approval is still required.</span></div>}
            </div>
            <div className="section-title"><h3>Field confidence</h3></div>
            <div className="confidence">{Object.entries(selected.confidence||{}).map(([k,v])=><div key={k}><span>{pretty(k)}</span><em className={`confidence-${v}`}>{pretty(v)}</em></div>)}</div>
            <div className="review-box"><h3>Clerk decision</h3><p className="muted">Record a review outcome after checking the source invoice.</p><textarea placeholder="Add review notes (optional)" value={note} onChange={e=>setNote(e.target.value)}/><div className="actions"><button className="secondary" onClick={()=>review('NEEDS_REVIEW')}><Clock3 size={16}/> Keep for review</button><button className="danger" onClick={()=>review('REJECTED_BY_CLERK')}>Reject</button><button className="primary" onClick={()=>review('APPROVED_BY_CLERK')}><CheckCircle2 size={16}/> Clerk approved</button></div><small>Approval here records a human review only. No payment is initiated.</small></div>
          </>}
        </div>
      </section>
      <footer>InvoiceGuard prototype · AI-assisted extraction with human-in-the-loop verification</footer>
    </main>
  </div>
}
function Status({status}){let cls=status==='APPROVED_BY_CLERK'?'approved':status==='REJECTED_BY_CLERK'?'rejected':status==='READY_FOR_HUMAN_APPROVAL'?'ready':'needs';return <span className={`status ${cls}`}>{pretty(status)}</span>}
function Field({label,value,edit,onChange,type='text'}){return <label className="field"><span>{label}</span>{edit?<input type={type} value={value??''} onChange={e=>onChange(e.target.value)}/>:<b>{value??'—'}</b>}</label>}
