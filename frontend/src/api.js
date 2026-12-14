import axios from 'axios'

const API = axios.create({ baseURL: 'http://localhost:8000' })

export const analyserTexte  = (bl, bc, id) => API.post('/analyse/texte',   { contenu_bl: bl, contenu_bc: bc, id_reception: id })
export const analyserFichiers = (form)       => API.post('/analyse/fichiers', form, { headers: { 'Content-Type': 'multipart/form-data' }, timeout: 120000 })
export const getHistorique  = ()             => API.get('/historique')
export const getReception   = (id)           => API.get(`/historique/${id}`)
export const getPdfUrl      = (id)           => `http://localhost:8000/historique/${id}/pdf`
export const getDemoData    = ()             => API.get('/demo')
export const checkHealth    = ()             => API.get('/health')
