# 🔧 Guide de Dépannage Avancé

## Problèmes Courants et Solutions

### 🐛 Backend

#### Problème: ModuleNotFoundError
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solutions:**
1. Vérifier que l'environnement virtuel est activé:
   ```bash
   source venv/bin/activate
   ```

2. Réinstaller les dépendances:
   ```bash
   pip install -r requirements.txt
   ```

3. Vérifier Python version (3.8+):
   ```bash
   python --version
   ```

---

#### Problème: ANTHROPIC_API_KEY not found
```
Error: ANTHROPIC_API_KEY not configured
```

**Solutions:**
1. Vérifier le fichier `.env`:
   ```bash
   cat backend/.env | grep ANTHROPIC_API_KEY
   ```

2. Créer `.env` s'il n'existe pas:
   ```bash
   cp backend/.env.example backend/.env
   ```

3. Ajouter votre clé:
   ```bash
   echo "ANTHROPIC_API_KEY=sk-ant-XXXX" >> backend/.env
   ```

4. Vérifier que la clé est valide sur https://console.anthropic.com

---

#### Problème: Port 8000 déjà utilisé
```
Address already in use
```

**Solutions:**
1. Vérifier quel process utilise le port:
   ```bash
   lsof -i :8000
   ```

2. Tuer le process:
   ```bash
   lsof -ti:8000 | xargs kill -9
   ```

3. Utiliser un autre port:
   ```bash
   # Dans backend/.env
   BACKEND_PORT=8001
   ```

---

#### Problème: Connection refused (frontend → backend)
```
Error: Failed to connect to http://localhost:8000
```

**Solutions:**
1. Vérifier que le backend tourne:
   ```bash
   curl http://localhost:8000/
   ```

2. Vérifier que le backend est sur le bon port:
   ```bash
   lsof -i :8000
   ```

3. Vérifier les logs du backend

4. Redémarrer le backend:
   ```bash
   cd backend
   python main.py
   ```

---

#### Problème: Claude API timeout
```
API request timed out
```

**Solutions:**
1. Vérifier la connexion internet
2. Vérifier que la clé API est valide
3. Augmenter le timeout dans `claude_handler.py`:
   ```python
   message = self.client.messages.create(
       model=self.model,
       max_tokens=1024,
       timeout=30,  # Augmenter si nécessaire
       messages=[...]
   )
   ```

---

### 🎨 Frontend

#### Problème: npm install échoue
```
npm ERR! code ERESOLVE
```

**Solutions:**
1. Supprimer node_modules et package-lock.json:
   ```bash
   rm -rf node_modules package-lock.json
   ```

2. Nettoyer le cache npm:
   ```bash
   npm cache clean --force
   ```

3. Réinstaller:
   ```bash
   npm install
   ```

4. Si ça échoue, utiliser --legacy-peer-deps:
   ```bash
   npm install --legacy-peer-deps
   ```

---

#### Problème: Port 3000 déjà utilisé
```
Something is already running on port 3000
```

**Solutions:**
1. Tuer le process:
   ```bash
   lsof -ti:3000 | xargs kill -9
   ```

2. Utiliser un autre port:
   ```bash
   PORT=3001 npm start
   ```

---

#### Problème: React app blank/white screen
**Solutions:**
1. Ouvrir la console navigateur (F12)
2. Vérifier les erreurs JavaScript
3. Vérifier que le backend est connecté:
   ```bash
   curl http://localhost:8000/api/health
   ```

4. Vider le cache navigateur (Ctrl+Shift+Delete)
5. Hard refresh (Ctrl+Shift+R)

---

#### Problème: CORS errors
```
Cross-Origin Request Blocked
```

**Solutions:**
1. Vérifier CORS_ORIGINS dans backend/.env:
   ```env
   CORS_ORIGINS=["http://localhost:3000"]
   ```

2. Redémarrer le backend

3. Vérifier les logs du backend

4. Essayer sans le port si besoin:
   ```env
   CORS_ORIGINS=["http://localhost"]
   ```

---

### 🤖 FreeCAD

#### Problème: Script FreeCAD ne fonctionne pas
**Solutions:**
1. Ouvrir FreeCAD d'abord
2. Créer un nouveau document (File → New)
3. Ouvrir la console Python:
   - View → Panels → Python console
4. Vérifier que la console s'affiche
5. Copier-coller l'entier script
6. Appuyer Enter ligne par ligne si ça échoue
7. Vérifier les erreurs affichées

---

#### Problème: Syntax error dans le script
**Solutions:**
1. Vérifier la version de FreeCAD (0.20+)
2. Copier le script dans un éditeur texte d'abord
3. Vérifier l'indentation
4. Essayer les exemples du dossier `freecad_scripts/`
5. Signaler le bug avec le script exact

---

#### Problème: Model n'apparaît pas après exécution
**Solutions:**
1. Vérifier que le script s'est exécuté sans erreurs
2. Aller à View → Fit All (V, F)
3. Vérifier que l'objet est visible dans le tree view à gauche
4. Essayer un exemple simple (cube)
5. Vérifier les logs de la console FreeCAD

---

### 📊 API

#### Problème: 400 Bad Request
```json
{
  "detail": "Invalid parameters"
}
```

**Solutions:**
1. Vérifier le format JSON de la requête
2. Utiliser `test_api.py` pour tester:
   ```bash
   python test_api.py --description "Create a cube"
   ```

3. Vérifier les paramètres requis dans la documentation API
4. Vérifier les logs du backend

---

#### Problème: 500 Internal Server Error
**Solutions:**
1. Vérifier les logs du backend
2. Vérifier que Claude API fonctionne
3. Redémarrer le backend
4. Vérifier la configuration environment

---

#### Problème: Réponse lente
**Solutions:**
1. Vérifier la connexion internet
2. Vérifier la charge du serveur Claude
3. Vérifier que le backend n'est pas surchargé:
   ```bash
   top -p $(pgrep -f "python main.py")
   ```

4. Augmenter les timeouts si nécessaire

---

## Commandes Utiles

### Diagnostic
```bash
# Vérifier les ports
lsof -i :8000
lsof -i :3000

# Vérifier les processus Python
ps aux | grep python

# Vérifier la santé de l'API
curl http://localhost:8000/api/health

# Tester un design
python test_api.py --health
python test_api.py --description "Create a cube"
```

### Nettoyage
```bash
# Tuer les processus
lsof -ti:8000 | xargs kill -9
lsof -ti:3000 | xargs kill -9

# Réinitialiser les dépendances
rm -rf backend/venv
rm -rf frontend/node_modules
```

### Logs
```bash
# Voir les logs du backend
tail -f backend/server.log

# Voir les logs frontend (dans le navigateur)
F12 → Console tab
```

---

## Déploiement Troubleshooting

### Docker Issues

#### Problème: Docker build échoue
```bash
# Nettoyer les images
docker system prune -a

# Rebuild
docker-compose build --no-cache
```

#### Problème: Les services ne se connectent pas
```bash
# Vérifier les networks
docker network ls

# Vérifier les connexions
docker-compose logs
```

---

## Performance Optimization

### Backend
```python
# Dans claude_handler.py - augmenter cache
self.conversation_history = []  # Limite la taille
```

### Frontend
```javascript
// Optimiser les re-renders
// Utiliser React.memo() pour les composants
// Utiliser useCallback pour les fonctions
```

---

## Rollback & Revert

### Si quelque chose casse
```bash
# Revert les changements git
git status
git diff
git checkout -- .

# Réinstaller depuis zéro
rm -rf backend/venv frontend/node_modules
./setup.sh
```

---

## Debugging Avancé

### Backend
```python
# Ajouter du logging
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("Message de debug")
```

### Frontend
```javascript
// Ajouter du logging
console.log("Debug:", variable);
console.error("Error:", error);
```

---

## Support Supplémentaire

1. Vérifier les logs
2. Consulter la documentation (README.md, API.md)
3. Essayer les exemples fournis
4. Vérifier la configuration
5. Signaler un bug avec tous les détails

---

## Checklist Debug

- [ ] Backend tourne sur port 8000
- [ ] Frontend tourne sur port 3000
- [ ] ANTHROPIC_API_KEY est configurée
- [ ] FreeCAD console Python ouverte
- [ ] Aucun port occupé
- [ ] Connexion internet OK
- [ ] Clé API valide
- [ ] Python 3.8+ installé
- [ ] Node.js 16+ installé
- [ ] Fichiers de config corrects

---

**Bonne chance! 🚀**
