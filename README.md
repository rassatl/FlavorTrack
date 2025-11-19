# Flask Boilerplate

Un projet Flask simple avec une structure de base.

## Installation

1. Créer un environnement virtuel :

```bash
python -m venv venv
```

2. Activer l'environnement virtuel :

- Windows :
```cmd
. venv\Scripts\activate
```
- Linux/Mac :
```bash
. venv/bin/activate
```

3. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## Lancement

Pour lancer l'application :
```bash
python app.py
```

L'application sera accessible à l'adresse : http://127.0.0.1:5000


## Aides

### Structure du Projet

L'architecture du projet reprend le modèle MVC (Modèle-Vue-Contrôleur) de base :
- Modèle:
  - `models/` : Contient les modèles de données.
- Vue:
  - `templates/` : Contient les templates HTML pour le rendu des pages.
  - `static/` : Contient les fichiers statiques comme le CSS, JavaScript et les images.
- Contrôleur:
  - `app.py` : Point d'entrée de l'application Flask.
    - Ce fichier gère les routes et la logique de l'application.
  - `database.sql` : Script SQL pour initialiser la base de données.
  - `controllers/` : Contient l'intéraction avec la base de données et la logique métier.
    

La structure finale du projet sera :
```
.
├── controllers/
│   └── user_controller.py
├── models/
│   └── user.py
├── static/
│   └── styles.css
├── templates/
│   ├── layout.html
│   └── index.html
├── .gitignore
├── app.py
├── README.md
├── database.sql
└── requirements.txt
```

### Base de Données

La base de données est initialisée à partir du fichier `database.sql` lors du premier lancement de l'application. Ce fichier contient les instructions SQL nécessaires pour créer les tables requises.

Dans le cas où la base de données n'existe pas, elle est créée automatiquement et le script SQL est exécuté pour configurer les tables.

#### Création d'un utilisateur administrateur

Lors de l'initialisation de la base de données, un utilisateur administrateur par défaut est créé avec les informations suivantes :
- **Nom d'utilisateur** : `admin`
- **Mot de passe** : `adminpassword`

Le code correspondant se trouve dans `app.py` et utilise la fonction `generate_password_hash` de `werkzeug.security` pour stocker le mot de passe de manière sécurisée.

```python
admin_user = User("admin", generate_password_hash("adminpassword"))
db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", admin_user.login, admin_user.password_hash)
```