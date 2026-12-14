import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getPdfUrl } from '../api'

const TABS = ['🎯 Décision', '📋 Documents', '⚠️ Écarts', '📸 Dommages', '📧 Email']

export default function Resultats() {
  const navigate = useNavigate()
  const [etat, setEtat]   = useState(null)
  const [tab,  setTab]    = useState(0)

  useEffect(() => {
    const raw = sessionStorage.getItem('logitrack_resultat')
    if (raw) setEtat(JSON.parse(raw))
  }, [])

  if (!etat) return (
    <div className="card">
      <div className="alert alert-info">
        💡 Aucun résultat disponible. Lancez d'abord une analyse.
      </div>
      <button className="btn btn-secondary" style={{marginTop:'1rem'}} onClick={() => navigate('/')}>
        → Nouvelle réception
      </button>
    </div>
  )

  const ecarts   = etat.ecarts   || []
  const dommages = etat.dommages || []
  const domreels = dommages.filter(d => d.gravite !== 'aucun')
  const decision = etat.decision || {}
  const dec      = decision.decision || 'N/A'

  const decConfig = {
    accepter:             { label: '✅ LIVRAISON ACCEPTÉE',       cls: 'accepter' },
    accepter_sous_reserve:{ label: '⚠️ ACCEPTÉE SOUS RÉSERVE',   cls: 'accepter_sous_reserve' },
    refuser:              { label: '❌ LIVRAISON REFUSÉE',        cls: 'refuser' },
  }
  const { label: decLabel, cls: decCls } = decConfig[dec] || { label: dec, cls: '' }

  return (
    <div>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.5rem'}}>
        <h2 style={{color:'#1E3A5F'}}>📊 Résultats — {etat.id_reception}</h2>
        <button className="btn btn-secondary" onClick={() => { sessionStorage.removeItem('logitrack_resultat'); navigate('/') }}>
          🔙 Nouvelle analyse
        </button>
      </div>

      {/* Métriques */}
      <div className="metrics">
        <div className="metric-card">
          <div className="metric-value">{ecarts.length}</div>
          <div className="metric-label">Écarts détectés</div>
        </div>
        <div className="metric-card">
          <div className="metric-value">{domreels.length}</div>
          <div className="metric-label">Colis endommagés</div>
        </div>
        <div className="metric-card">
          <div className="metric-value">{(etat.noms_photos||[]).length}</div>
          <div className="metric-label">Photos analysées</div>
        </div>
        <div className="metric-card">
          <div className="metric-value" style={{fontSize:'1.2rem'}}>{decLabel.split(' ')[0]}</div>
          <div className="metric-label">{dec.replace(/_/g,' ')}</div>
        </div>
      </div>

      {/* Tabs */}
      <div className="tabs">
        {TABS.map((t,i) => (
          <button key={i} className={`tab-btn ${tab===i?'active':''}`} onClick={() => setTab(i)}>{t}</button>
        ))}
      </div>

      {/* Tab 0 — Décision */}
      {tab === 0 && (
        <div className="card">
          <div className={`decision-badge decision-${decCls}`}>{decLabel}</div>
          {decision.urgence_reclamation && (
            <div className="urgence-banner">
              ⏰ Réclamation urgente — délai : {decision.delai_reclamation || '3 jours ouvrés'}
            </div>
          )}
          <p><strong>Justification :</strong></p>
          <p style={{marginTop:'0.5rem', marginBottom:'1rem', lineHeight:'1.6'}}>{decision.justification}</p>

          {decision.regles_citees?.length > 0 && (
            <>
              <p><strong>Règles appliquées :</strong></p>
              <ul className="regles-list" style={{marginTop:'0.5rem'}}>
                {decision.regles_citees.map((r,i) => <li key={i}>{r}</li>)}
              </ul>
            </>
          )}
          {decision.reserves?.length > 0 && (
            <div className="alert alert-warning" style={{marginTop:'1rem'}}>
              <strong>Réserves à noter sur le bon de livraison :</strong>
              <ul style={{marginTop:'0.5rem', paddingLeft:'1.2rem'}}>
                {decision.reserves.map((r,i) => <li key={i}>{r}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Tab 1 — Documents */}
      {tab === 1 && (
        <div className="grid-2">
          <div className="card">
            <h3>Bon de Livraison</h3>
            <pre>{JSON.stringify(etat.bon_livraison, null, 2)}</pre>
          </div>
          <div className="card">
            <h3>Bon de Commande</h3>
            <pre>{JSON.stringify(etat.bon_commande, null, 2)}</pre>
          </div>
        </div>
      )}

      {/* Tab 2 — Écarts */}
      {tab === 2 && (
        <div className="card">
          {ecarts.length === 0
            ? <div className="alert alert-success">✅ Aucun écart — livraison conforme.</div>
            : ecarts.map((e,i) => (
              <div key={i} className="ecart-item">
                <div>
                  <span className="ecart-ref">{e.reference}</span>
                  <span className="ecart-type">{e.type_ecart?.replace(/_/g,' ')}</span>
                </div>
                <div className="ecart-vals">
                  <div className="val-item"><div className="val-num">{e.valeur_commande ?? '—'}</div><div className="val-lbl">Commandé</div></div>
                  <div className="val-item"><div className="val-num">{e.valeur_recue ?? '—'}</div><div className="val-lbl">Reçu</div></div>
                </div>
                <div className="ecart-desc">{e.description}</div>
              </div>
            ))
          }
        </div>
      )}

      {/* Tab 3 — Dommages */}
      {tab === 3 && (
        <div className="card">
          {domreels.length === 0
            ? <div className="alert alert-success">✅ Aucun dommage constaté.</div>
            : domreels.map((d,i) => {
              const ico = {mineur:'🟡',majeur:'🟠',critique:'🔴'}[d.gravite] || '⚪'
              return (
                <div key={i} className="dommage-item">
                  <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
                    <span style={{fontWeight:700}}>{ico} Colis #{d.colis_id} — {d.type_dommage?.replace(/_/g,' ')}</span>
                    <span className={`gravite-badge gravite-${d.gravite}`}>{d.gravite?.toUpperCase()}</span>
                  </div>
                  <p style={{marginTop:'0.5rem', fontSize:'0.88rem', color:'#555'}}>{d.description}</p>
                  {d.photo_reference && <p style={{fontSize:'0.8rem', color:'#aaa', marginTop:'0.3rem'}}>📷 {d.photo_reference}</p>}
                </div>
              )
            })
          }
        </div>
      )}

      {/* Tab 4 — Email */}
      {tab === 4 && (
        <div className="card">
          {etat.email_reclamation
            ? <>
                <h3>📧 Brouillon d'email de réclamation</h3>
                <div className="email-box">{etat.email_reclamation}</div>
                <p style={{marginTop:'0.8rem', fontSize:'0.82rem', color:'#888'}}>
                  Copiez ce texte dans votre client email (Outlook, Thunderbird…)
                </p>
              </>
            : <div className="alert alert-success">✅ Aucune réclamation nécessaire.</div>
          }
        </div>
      )}

      {/* Télécharger PDF */}
      {etat.id_reception && (
        <div style={{marginTop:'1rem'}}>
          <a href={getPdfUrl(etat.id_reception)} target="_blank" rel="noreferrer">
            <button className="btn btn-primary">📄 Télécharger le constat PDF</button>
          </a>
        </div>
      )}
    </div>
  )
}
