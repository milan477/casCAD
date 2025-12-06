# ClAuDe - Installation & Démarrage Complet

## 🎯 Vue d'ensemble

**ClAuDe** est un copilot IA qui convertit des descriptions textuelles en modèles CAD FreeCAD. Le projet est composé de :

```
┌─────────────────────────────────────────────────────────────┐
│                    ClAuDe CAD Copilot                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐          ┌──────────────────┐             │
│  │   Frontend   │◄────────►│  Backend (API)   │             │
│  │    React     │  HTTP    │   FastAPI        │             │
│  │  Port: 3000  │          │  Port: 8000      │             │
│  └──────────────┘          └────────┬─────────┘             │
│                                     │                       │
│                            ┌────────▼──────────┐            │
│                            │   Claude API      │            │
│                            │  (Anthropic)      │            │
│                            └───────────────────┘            │
│                                                               │
│                            ┌───────────────────┐            │
│                            │  FreeCAD Scripts  │            │
│                            │  Generator (Py)   │            │
│                            └───────────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Prérequis

- **Python 3.8+** : [Installer](https://www.python.org/downloads/)
- **Node.js 16+** : [Installer](https://nodejs.org/)
- **FreeCAD 0.20+** : [Installer](https://www.freecad.org/)
- **Clé API Claude** : [Obtenir une clé](https://console.anthropic.com)

## ⚡ Installation rapide (5 minutes)

### Étape 1: Télécharger le projet
```bash
# Le dossier est déjà créé à:
# ~/Library/Mobile Documents/com~apple~CloudDocs/Documents/UC Berkeley/ClAuDe/ClAuDe
cd ~/Library/Mobile\ Documents/com~apple~CloudDocs/Documents/UC\ Berkeley/ClAuDe/ClAuDe
```

### Étape 2: Setup automatique (recommandé)
```bash
chmod +x setup.sh
./setup.sh
```

Ceci va :
- ✅ Créer un environnement virtuel Python
- ✅ Installer toutes les dépendances Python
- ✅ Installer toutes les dépendances Node
- ✅ Créer le fichier `.env`

### Étape 3: Configurer les clés API
```bash
# Éditer le fichier backend/.env
nano backend/.env

# Ou avec votre éditeur préféré
code backend/.env
```

Remplacer :
```env
ANTHROPIC_API_KEY=votre_clé_api_here
```

### Étape 4: Lancer le projet
```bash
# Option 1: Script automatique
chmod +x start.sh
./start.sh

# Option 2: Manuel
# Terminal 1 - Backend
cd backend
source venv/bin/activate
python main.py

# Terminal 2 - Frontend
cd frontend
npm start
```

### Étape 5: Utiliser
Ouvrir http://localhost:3000 dans votre navigateur ! 🎉

---

## 📁 Structure du projet

```
ClAuDe/
│
├── 📂 backend/                 # API Python FastAPI
│   ├── main.py                 # Point d'entrée principal
│   ├── config.py               # Configuration
│   ├── claude_handler.py        # Intégration Claude IA
│   ├── freecad_generator.py     # Générateur de scripts FreeCAD
│   ├── requirements.txt         # Dépendances Python
│   ├── .env.example             # Template env
│   └── .env                     # Configuration locale (SECRET)
│
├── 📂 frontend/                # Application React
│   ├── 📂 src/
│   │   ├── components/          # Composants React
│   │   │   ├── DesignForm.js
│   │   │   ├── ChatInterface.js
│   │   │   └── ScriptViewer.js
│   │   ├── store/               # State management (Zustand)
│   │   │   └── designStore.js
│   │   ├── styles/              # Fichiers CSS
│   │   ├── App.js               # Composant principal
│   │   ├── index.js
│   │   └── App.css
│   ├── 📂 public/
│   │   └── index.html
│   └── package.json             # Dépendances Node
│
├── 📂 freecad_scripts/          # Exemples de scripts
│   ├── example_simple_cube.py
│   ├── example_cylinder.py
│   └── example_box_with_hole.py
│
├── 📂 docs/                     # Documentation
│   ├── README.md                # Guide principal
│   ├── QUICKSTART.md            # Démarrage rapide
│   ├── API.md                   # Référence API
│   └── ROADMAP.md               # Plan de développement
│
├── .gitignore                   # Fichiers à ignorer Git
├── setup.sh                     # Script d'installation
├── start.sh                     # Script de démarrage
├── Dockerfile.backend           # Docker backend
├── Dockerfile.frontend          # Docker frontend
└── docker-compose.yml           # Configuration Docker Compose
```

---

## 🚀 Démarrage détaillé

### Backend

#### Installation
```bash
cd backend
python3 -m venv venv              # Créer environnement virtuel
source venv/bin/activate          # Activer l'env
pip install -r requirements.txt    # Installer dépendances
```

#### Configuration
```bash
cp .env.example .env
# Éditer .env et ajouter votre ANTHROPIC_API_KEY
```

#### Lancement
```bash
python main.py
# ✅ Serveur disponible à http://localhost:8000
```

### Frontend

#### Installation
```bash
cd frontend
npm install                       # Installer dépendances
```

#### Lancement
```bash
npm start
# ✅ App disponible à http://localhost:3000
```

---

## 💡 Premiers pas

### 1️⃣ Créer un design simple
1. Aller à l'onglet "Design"
2. Entrer : "Create a cube 100mm on each side"
3. Cliquer "Create Design"
4. Le script est généré automatiquement ! ✨

### 2️⃣ Voir le script généré
1. Aller à l'onglet "Script"
2. Voir le code Python pour FreeCAD
3. Cliquer "Copy" ou "Download"

### 3️⃣ Exécuter dans FreeCAD
1. Ouvrir FreeCAD
2. File → New
3. View → Panels → Python console
4. Copier-coller le script
5. Appuyer sur Enter → Votre modèle 3D apparaît ! 🎨

### 4️⃣ Discuter avec Claude
1. Aller à l'onglet "Chat"
2. Poser des questions : "How do I make this stronger?"
3. Claude répond avec des conseils de conception

---

## 📝 Exemples de prompts

### Simple
```
Create a cube 100mm on each side
```

### Moyen
```
Create a rectangular box 200mm x 150mm x 100mm with rounded corners
```

### Complexe
```
Design a box 200x150x100mm with a circular hole of 20mm diameter in the center and 4 corner holes for mounting
```

---

## 🐳 Avec Docker (Alternative)

```bash
# Démarrer avec Docker Compose
docker-compose up -d

# Les services seront disponibles à:
# - Backend: http://localhost:8000
# - Frontend: http://localhost:3000

# Arrêter
docker-compose down
```

---

## 🆘 Troubleshooting

| Problème | Solution |
|----------|----------|
| **Port 8000 occupé** | `lsof -ti:8000 \| xargs kill -9` |
| **Port 3000 occupé** | `lsof -ti:3000 \| xargs kill -9` |
| **API Key error** | Vérifier que `ANTHROPIC_API_KEY` est dans `.env` |
| **Frontend ne se connecte pas** | Vérifier que le backend est en cours d'exécution |
| **Script FreeCAD échoue** | Ouvrir d'abord la Python console dans FreeCAD |
| **Module Python manquant** | `pip install -r requirements.txt` |

---

## 📚 Documentation complète

- **[README.md](./README.md)** - Guide complet du projet
- **[QUICKSTART.md](./docs/QUICKSTART.md)** - Démarrage rapide
- **[API.md](./docs/API.md)** - Référence complète de l'API
- **[ROADMAP.md](./docs/ROADMAP.md)** - Plans futurs

---

## 🔑 Variables d'environnement

### Backend (.env)
```env
# API Claude
ANTHROPIC_API_KEY=sk-ant-...

# Server
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
ENVIRONMENT=development

# CORS
CORS_ORIGINS=["http://localhost:3000"]
```

---

## 📊 Architecture

```
User Request (Web)
      ↓
   Frontend (React)
      ↓
   Backend API (FastAPI)
      ↓
   Claude API (Anthropic)
      ↓
   Extraction de paramètres
      ↓
   FreeCAD Script Generator
      ↓
   Script Python
      ↓
   User copie dans FreeCAD
      ↓
   Modèle 3D visualisé ✨
```

---

## 🔄 Workflow type

```mermaid
graph TD
    A["Utilisateur entre une description"] -->|POST /api/design| B["API Backend"]
    B --> C["Claude analyse le texte"]
    C --> D["Extraction des paramètres"]
    D --> E["Générateur FreeCAD"]
    E --> F["Script Python généré"]
    F --> G["Frontend affiche le script"]
    G --> H["Utilisateur copie dans FreeCAD"]
    H --> I["Exécute dans Python console"]
    I --> J["Modèle 3D créé"]
```

---

## 🎓 Conseils d'utilisation

1. **Soyez précis** : "Cube 100mm" fonctionne mieux que "un grand cube"
2. **Utilisez les unités** : "50mm radius" vs juste "50 radius"
3. **Parlez à Claude** : Utilisez le chat pour affiner votre design
4. **Exportez/Sauvegardez** : Téléchargez les scripts générés pour les réutiliser

---

## 📞 Support

- 📖 Consulter la documentation
- 🐛 Signaler un bug
- 💡 Suggérer une fonctionnalité
- 💬 Rejoindre la communauté

---

## ⚖️ Licence

MIT License - Libre d'utilisation et de modification

---

## 🎉 Prêt à démarrer ?

```bash
# Une commande pour tout lancer :
chmod +x start.sh && ./start.sh
```

**Happy Designing! 🚀🎨**
