import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { analyserTexte, getDemoData } from '../api'

export default function Demo() {
  const navigate = useNavigate()
  const [bl,      setBl]      = useState('')
  const [bc,      setBc]      = useState('')
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  useEffect(() => {
    getDemoData().then(r => { setBl(r.data.bl); setBc(r.data.bc) }).catch(() => {})
  }, [])

  async function lancer() {
    setLoading(true)
    setError(null)
    try {
      const res = await analyserTexte(bl, bc)
      sessionStorage.setItem('logitrack_resultat', JSON.stringify(res.data))
      navigate('/resultats')
    } catch (e) {
      setError(e.response?.data?.detail || e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 style={{color:'#1E3A5F', marginBottom:'0.5rem'}}>🧪 Démonstration</h2>
      <div className="alert alert-info" style={{marginBottom:'1.5rem'}}>
        BL et BC de test avec 4 écarts volontaires. Aucune configuration supplémentaire requise.
      </div>

      {error && <div className="alert alert-error">❌ {error}</div>}

      <div className="grid-2">
        <div className="card">
          <h3>Bon de Livraison</h3>
          <pre style={{fontSize:'0.8rem'}}>{bl}</pre>
        </div>
        <div className="card">
          <h3>Bon de Commande</h3>
          <pre style={{fontSize:'0.8rem'}}>{bc}</pre>
        </div>
      </div>

      <div className="card">
        <h3>Écarts attendus</h3>
        <table>
          <thead><tr><th>Référence</th><th>Type</th><th>Détail</th></tr></thead>
          <tbody>
            <tr><td>A-1032</td><td>Quantité manquante</td><td>45 reçus / 50 commandés</td></tr>
            <tr><td>D-4010</td><td>Référence absente</td><td>10 palettes non livrées</td></tr>
            <tr><td>E-5021</td><td>Référence absente</td><td>30 feuilles mousse non livrées</td></tr>
            <tr><td>F-9999</td><td>Référence inconnue</td><td>Colle industrielle non commandée</td></tr>
          </tbody>
        </table>
      </div>

      {loading ? (
        <div className="spinner-wrap">
          <div className="spinner" />
          <div className="spinner-text">🔄 Analyse en cours…</div>
          <div style={{color:'#aaa', fontSize:'0.85rem'}}>20–40 secondes</div>
        </div>
      ) : (
        <button className="btn btn-primary" onClick={lancer}>
          🚀 Lancer la démo
        </button>
      )}
    </div>
  )
}
