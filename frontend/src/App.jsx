import { Routes, Route, NavLink } from 'react-router-dom'
import Nouvelle from './pages/Nouvelle'
import Resultats from './pages/Resultats'
import Historique from './pages/Historique'
import Demo from './pages/Demo'
import './App.css'

export default function App() {
  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1>📦 LogiTrack</h1>
          <p>Vérification des bons de livraison · Détection des colis endommagés</p>
        </div>
      </header>

      <div className="app-body">
        <nav className="sidebar">
          <div className="sidebar-title">Navigation</div>
          <NavLink to="/"          className={({isActive}) => isActive ? 'nav-link active' : 'nav-link'}>🆕 Nouvelle réception</NavLink>
          <NavLink to="/resultats" className={({isActive}) => isActive ? 'nav-link active' : 'nav-link'}>📊 Résultats</NavLink>
          <NavLink to="/historique"className={({isActive}) => isActive ? 'nav-link active' : 'nav-link'}>📚 Historique</NavLink>
          <NavLink to="/demo"      className={({isActive}) => isActive ? 'nav-link active' : 'nav-link'}>🧪 Démo</NavLink>
          <div className="sidebar-info">
            <div className="sidebar-section">Agents actifs</div>
            <div className="agent-item">📄 Extraction LLM</div>
            <div className="agent-item">🔍 Rapprochement</div>
            <div className="agent-item">👁️ Inspection visuelle</div>
            <div className="agent-item">📚 Conformité RAG</div>
            <div className="agent-item">📋 PDF + Email</div>
          </div>
        </nav>

        <main className="main-content">
          <Routes>
            <Route path="/"          element={<Nouvelle />} />
            <Route path="/resultats" element={<Resultats />} />
            <Route path="/historique"element={<Historique />} />
            <Route path="/demo"      element={<Demo />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}
