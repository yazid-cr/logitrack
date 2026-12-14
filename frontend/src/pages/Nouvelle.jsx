import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { analyserTexte, analyserFichiers } from '../api'

export default function Nouvelle() {
  const navigate = useNavigate()
  const [bl, setBl]           = useState('')
  const [bc, setBc]           = useState('')
  const [fichierBl, setFichierBl] = useState(null)
  const [fichierBc, setFichierBc] = useState(null)
  const [photos, setPhotos]   = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState(null)

  async function lancer() {
    if (!bl && !bc && !fichierBl && !fichierBc) {
      setError('Veuillez fournir au moins un document BL ou BC.')
      return
    }
    setLoading(true)
    setError(null)
    try {
      let res
      if (fichierBl || fichierBc || photos.length > 0) {
        const form = new FormData()
        if (bl)        form.append('contenu_bl', bl)
        if (bc)        form.append('contenu_bc', bc)
        if (fichierBl) form.append('fichier_bl', fichierBl)
        if (fichierBc) form.append('fichier_bc', fichierBc)
        photos.forEach(p => form.append('photos', p))
        res = await analyserFichiers(form)
      } else {
        res = await analyserTexte(bl, bc)
      }
      sessionStorage.setItem('logitrack_resultat', JSON.stringify(res.data))
      navigate('/resultats')
    } catch (e) {
      setError(e.response?.data?.detail || e.message || 'Erreur lors de l\'analyse')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 style={{color:'#1E3A5F', marginBottom:'1.5rem'}}>🆕 Nouvelle réception</h2>

      {error && <div className="alert alert-error">❌ {error}</div>}

      <div className="grid-2">
        <div className="card">
          <h3>📄 Bon de livraison (BL)</h3>
          <label>Déposer un fichier PDF</label>
          <input type="file" accept=".pdf,.png,.jpg,.jpeg"
            onChange={e => setFichierBl(e.target.files[0])}
            style={{marginBottom:'1rem'}} />
          {fichierBl && <div className="alert alert-info" style={{marginBottom:'0.8rem'}}>📎 {fichierBl.name}</div>}
          <label>Ou coller le texte directement</label>
          <textarea rows={10} value={bl} onChange={e => setBl(e.target.value)}
            placeholder="BON DE LIVRAISON : BL-2026-...&#10;Date : ...&#10;Fournisseur : ...&#10;&#10;Référence    Désignation    Qté    Unité&#10;A-1032       Carton XL      45     pièce" />
        </div>

        <div className="card">
          <h3>📋 Bon de commande (BC)</h3>
          <label>Déposer un fichier PDF</label>
          <input type="file" accept=".pdf,.png,.jpg,.jpeg"
            onChange={e => setFichierBc(e.target.files[0])}
            style={{marginBottom:'1rem'}} />
          {fichierBc && <div className="alert alert-info" style={{marginBottom:'0.8rem'}}>📎 {fichierBc.name}</div>}
          <label>Ou coller le texte directement</label>
          <textarea rows={10} value={bc} onChange={e => setBc(e.target.value)}
            placeholder="BON DE COMMANDE : BC-2026-...&#10;Date : ...&#10;Fournisseur : ...&#10;&#10;Référence    Désignation    Qté    Unité&#10;A-1032       Carton XL      50     pièce" />
        </div>
      </div>

      <div className="card">
        <h3>📸 Photos des colis (optionnel)</h3>
        <input type="file" accept=".png,.jpg,.jpeg,.webp" multiple
          onChange={e => setPhotos(Array.from(e.target.files))} />
        {photos.length > 0 && (
          <div style={{marginTop:'0.8rem', display:'flex', gap:'0.5rem', flexWrap:'wrap'}}>
            {photos.map((p,i) => (
              <div key={i} className="alert alert-info" style={{margin:0, padding:'0.4rem 0.8rem', fontSize:'0.82rem'}}>
                📷 {p.name}
              </div>
            ))}
          </div>
        )}
      </div>

      {loading ? (
        <div className="spinner-wrap">
          <div className="spinner" />
          <div className="spinner-text">🔄 Analyse en cours… extraction → rapprochement → décision → rapport</div>
          <div style={{color:'#aaa', fontSize:'0.85rem'}}>20–40 secondes selon la complexité</div>
        </div>
      ) : (
        <button className="btn btn-primary" onClick={lancer}>
          🚀 Lancer l'analyse
        </button>
      )}
    </div>
  )
}
