# 📑 Index des fichiers ClAuDe

## 📂 Structure générale

```
ClAuDe/
├── backend/              (API Python)
├── frontend/             (App React)
├── freecad_scripts/      (Exemples)
├── docs/                 (Documentation)
└── Configuration files
```

## 📋 Tous les fichiers

### 🔧 Configuration racine

| Fichier | Description |
|---------|-------------|
| `setup.sh` | Script d'installation automatique |
| `start.sh` | Script de démarrage rapide |
| `checklist.sh` | Vérification pré-vol |
| `test_api.py` | Utilitaire de test d'API |
| `.gitignore` | Configuration Git |
| `docker-compose.yml` | Configuration Docker |
| `Dockerfile.backend` | Docker pour le backend |
| `Dockerfile.frontend` | Docker pour le frontend |

### 📚 Documentation racine

| Fichier | Description |
|---------|-------------|
| `README.md` | Vue d'ensemble générale (8.5KB) |
| `INSTALLATION.md` | Guide d'installation (10KB) |
| `PROJECT_SUMMARY.md` | Résumé du projet (10KB) |
| `BEST_PRACTICES.md` | Meilleures pratiques |
| `TROUBLESHOOTING.md` | Guide de dépannage |

### 🔙 Backend (Python)

| Fichier | Description | Lignes |
|---------|-------------|--------|
| `backend/main.py` | Serveur FastAPI principal | ~150 |
| `backend/config.py` | Configuration et paramètres | ~30 |
| `backend/claude_handler.py` | Intégration Claude IA | ~130 |
| `backend/freecad_generator.py` | Générateur scripts FreeCAD | ~400 |
| `backend/requirements.txt` | Dépendances Python | 9 packages |
| `backend/.env.example` | Template configuration | 8 variables |

**Dépendances:**
- fastapi==0.104.1
- uvicorn==0.24.0
- anthropic==0.7.1
- pydantic==2.5.0

### 🎨 Frontend (React)

| Fichier | Description |
|---------|-------------|
| `frontend/package.json` | Configuration npm |
| `frontend/public/index.html` | HTML d'entrée |
| `frontend/src/App.js` | Composant principal |
| `frontend/src/App.css` | Styles globaux |
| `frontend/src/index.js` | Point d'entrée React |
| `frontend/src/components/DesignForm.js` | Formulaire design |
| `frontend/src/components/ChatInterface.js` | Chat avec Claude |
| `frontend/src/components/ScriptViewer.js` | Visualiseur de scripts |
| `frontend/src/store/designStore.js` | Gestion d'état (Zustand) |
| `frontend/src/styles/DesignForm.css` | Styles formulaire |
| `frontend/src/styles/ChatInterface.css` | Styles chat |
| `frontend/src/styles/ScriptViewer.css` | Styles viewer |

**Dépendances principales:**
- react@18.2.0
- zustand@4.4.0
- axios@1.6.0
- lucide-react@0.294.0

### 🤖 Scripts FreeCAD

| Fichier | Description |
|---------|-------------|
| `freecad_scripts/example_simple_cube.py` | Cube 100x100x100mm |
| `freecad_scripts/example_cylinder.py` | Cylindre 50mm radius |
| `freecad_scripts/example_box_with_hole.py` | Boîte avec trou |

### 📖 Documentation (docs/)

| Fichier | Description |
|---------|-------------|
| `docs/README.md` | Lien vers README racine |
| `docs/API.md` | Référence API complète |
| `docs/QUICKSTART.md` | Démarrage rapide (5 min) |
| `docs/ROADMAP.md` | Plan de développement futur |

## 📊 Statistiques du projet

```
Total Fichiers: 36
Taille totale: ~216KB

Répartition:
- Backend: 6 fichiers (~200KB Python)
- Frontend: 12 fichiers (~150KB JS/CSS)
- Documentation: 9 fichiers (~60KB Markdown)
- FreeCAD Scripts: 3 fichiers (~5KB)
- Configuration: 6 fichiers (~1KB)
```

## 🚀 Ordre de démarrage recommandé

1. **Lire d'abord:**
   - `README.md` - Vue d'ensemble
   - `INSTALLATION.md` - Instructions

2. **Configurer:**
   - `backend/.env` - Ajouter clé Claude
   - `setup.sh` - Installer dépendances

3. **Lancer:**
   - `start.sh` - Démarrer services
   - `http://localhost:3000` - Accéder l'app

4. **Tester:**
   - `test_api.py` - Tester l'API
   - `freecad_scripts/` - Voir exemples

## 📚 Documentation par sujet

### Installation & Setup
- `INSTALLATION.md` - Guide complet
- `QUICKSTART.md` - 5 minutes
- `setup.sh` - Automatisé
- `checklist.sh` - Vérification

### Utilisation
- `README.md` - Vue d'ensemble
- `docs/API.md` - Référence API
- `docs/ROADMAP.md` - Plans futurs

### Dépannage
- `TROUBLESHOOTING.md` - Problèmes courants
- `BEST_PRACTICES.md` - Bonnes pratiques
- `test_api.py` - Test l'API

### Code
- `backend/main.py` - API
- `frontend/src/App.js` - Interface
- `freecad_scripts/*.py` - Exemples

## 🔑 Fichiers clés

| Important | Fichier | Raison |
|-----------|---------|--------|
| 🔴 CRITIQUE | `backend/.env` | Contient la clé API Claude |
| 🟠 IMPORTANT | `setup.sh` | Installation dépendances |
| 🟠 IMPORTANT | `backend/main.py` | Serveur API |
| 🟠 IMPORTANT | `frontend/src/App.js` | Interface principale |
| 🟡 UTILE | `test_api.py` | Tester l'API |
| 🟡 UTILE | `start.sh` | Démarrer services |

## 💻 Modification rapide

### Pour modifier le backend:
- Code Python: `backend/*.py`
- Configuration: `backend/.env`
- Dépendances: `backend/requirements.txt`

### Pour modifier le frontend:
- Composants: `frontend/src/components/*.js`
- Styles: `frontend/src/styles/*.css`
- Logique: `frontend/src/App.js`
- État: `frontend/src/store/designStore.js`

### Pour ajouter un script FreeCAD:
- Placer dans: `freecad_scripts/`
- Nommer: `example_*.py`
- Suivre le format: `example_simple_cube.py`

## 🔍 Quick Search

**Je cherche comment...**

| Question | Fichier |
|----------|---------|
| Démarrer le projet | `QUICKSTART.md` |
| Installer les dépendances | `INSTALLATION.md` |
| Utiliser l'API | `docs/API.md` |
| Dépanner un problème | `TROUBLESHOOTING.md` |
| Suivre les bonnes pratiques | `BEST_PRACTICES.md` |
| Voir un exemple | `freecad_scripts/` |
| Tester l'API | `test_api.py` |
| Configurer la clé Claude | `backend/.env` |

## 📞 Fichiers de support

- `README.md` - Commence ici
- `INSTALLATION.md` - Si problème d'installation
- `QUICKSTART.md` - Pour démarrage rapide
- `BEST_PRACTICES.md` - Pour bien coder
- `TROUBLESHOOTING.md` - Si quelque chose casse

---

**Dernière mise à jour:** 5 décembre 2024
**Projet:** ClAuDe - CAD Copilot pour FreeCAD
**Version:** 1.0.0
