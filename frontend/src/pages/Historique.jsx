import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getHistorique, getReception, getPdfUrl } from '../api'

export default function Historique() {
  const navigate = useNavigate()
  const [items,   setItems]   = useState([])
  const [loading, setLoading] = useState(true)
  const [error,   setError]   = useState(null)

  useEffect(() => {
    getHistorique()
      .then(r => setItems(r.data))
      .catch(e => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  async function voirResultat(id) {
    try {
      const r = await getReception(id)
      sessionStorage.setItem('logitrack_resultat', JSON.stringify(r.data))
      navigate('/resultats')
    } catch (e) {
      alert('Erreur : ' + e.message)
    }
  }

  const icones = { accepter:'✅', accepter_sous_reserve:'⚠️', refuser:'❌' }

  if (loading) return <div className="spinner-wrap"><div className="spinner" /><div className="spinner-text">Chargement…</div></div>
  if (error)   return <div className="alert alert-error">❌ {error}</div>

  return (
    <div>
      <h2 style={{color:'#1E3A5F', marginBottom:'1.5rem'}}>📚 Historique des réceptions</h2>

      {items.length === 0 ? (
        <div className="card">
          <div className="alert alert-info">📭 Aucune réception enregistrée. Lancez une analyse pour commencer.</div>
          <button className="btn btn-secondary" style={{marginTop:'1rem'}} onClick={() => navigate('/')}>
            → Nouvelle réception
          </button>
        </div>
      ) : (
        <>
          <p style={{color:'#888', marginBottom:'1rem', fontSize:'0.88rem'}}>{items.length} réception(s)</p>
          {items.map(item => (
            <div key={item.id_reception} className="hist-item">
              <div className="hist-icon">{icones[item.decision] || '❓'}</div>
              <div className="hist-info">
                <div className="hist-id">{item.id_reception}</div>
                <div className="hist-meta">
                  {item.date} &nbsp;·&nbsp; BL : {item.bl_numero} &nbsp;·&nbsp; {item.fournisseur}
                  &nbsp;·&nbsp; <strong>{item.nb_ecarts} écart(s)</strong>
                  &nbsp;·&nbsp; {item.nb_dommages} dommage(s)
                </div>
              </div>
              <div className="hist-actions">
                <button className="btn btn-secondary" style={{fontSize:'0.82rem', padding:'0.5rem 0.9rem'}}
                  onClick={() => voirResultat(item.id_reception)}>
                  📊 Résultats
                </button>
                {item.has_pdf && (
                  <a href={getPdfUrl(item.id_reception)} target="_blank" rel="noreferrer">
                    <button className="btn btn-secondary" style={{fontSize:'0.82rem', padding:'0.5rem 0.9rem'}}>
                      📄 PDF
                    </button>
                  </a>
                )}
              </div>
            </div>
          ))}
        </>
      )}
    </div>
  )
}
