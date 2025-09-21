from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error
import bcrypt
from datetime import datetime
import os
from functools import wraps

# Définir le chemin absolu du dossier des templates
template_dir = os.path.join(os.path.dirname(__file__), 'templates') 
app = Flask(__name__, template_folder=template_dir) # Créer l'application Flask
app.secret_key = '2004_M1_secret_key'  # Clé secrète pour les sessions

# Configuration de la base de données MySQL
DB_CONFIG = {
    'host': 'localhost',
    'database': '2025_M1',
    'user': 'root',
    'password': '',  
    'port': 3306
}

def get_db_connection():
    """Établit une connexion à la base de données MySQL"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Erreur de connexion à MySQL: {e}")
        return None

def login_required(f): # LOGIN_REQUIRED
    """Décorateur pour protéger les routes nécessitant une authentification"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vous devez être connecté pour accéder à cette page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/') # Création de la route pour la page d'accueil
def home(): 
    """Page d'accueil avec liens vers inscription et connexion"""
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST']) # Route pour l'inscription
# GET pour afficher le formulaire, POST pour traiter les données
def register():
    """Page d'inscription - création de compte utilisateur"""
    if request.method == 'POST': #Si l'utilisateur soumet le formulaire
        user_login = request.form['user_login']     # Récupérer les données du formulaire
        user_compte_id = request.form['user_compte_id']
        user_password = request.form['user_password']
        user_mail = request.form['user_mail']
        
        # Validation des données de formulaire
        if not all([user_login, user_compte_id, user_password, user_mail]):
            flash('Tous les champs sont obligatoires.', 'error')
            return render_template('register.html')
        
        try:
            user_compte_id = int(user_compte_id)
            if user_compte_id <= 0:
                raise ValueError
        except ValueError:
            flash('L\'ID de compte doit être un nombre entier positif.', 'error')
            return render_template('register.html')
        
        # Hashage du mot de passe avec bcrypt
        hashed_password = bcrypt.hashpw(user_password.encode('utf-8'), bcrypt.gensalt())
        #salt c'est un texte aléatoire ajouté au mot de passe avant le hashage pour renforcer la sécurité
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Vérifier si l'email, le login ou l'ID de compte existe déjà
                cursor.execute("SELECT user_id FROM user WHERE user_mail = %s OR user_login = %s OR user_compte_id = %s", 
                             (user_mail, user_login, user_compte_id))
                existing_user = cursor.fetchone()
                
                if existing_user:
                    flash('Email, nom d\'utilisateur ou ID de compte déjà utilisé.', 'error')
                    return render_template('register.html')
                
                # Insérer le nouvel utilisateur (user_compte_id sera fourni par l'utilisateur)
                insert_query = """
                INSERT INTO user (user_login, user_password, user_compte_id, user_mail) 
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(insert_query, (user_login, hashed_password, user_compte_id, user_mail))
                connection.commit()
                
                flash('Inscription réussie! Vous pouvez maintenant vous connecter.', 'success')
                return redirect(url_for('login'))
                
            except Error as e:
                flash(f'Erreur lors de l\'inscription: {e}', 'error')
            finally:
                cursor.close()
                connection.close()
        else:
            flash('Erreur de connexion à la base de données.', 'error')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST']) # Route pour la connexion
def login():
    """Page de connexion - authentification utilisateur"""
    if request.method == 'POST':
        user_login = request.form['user_login']
        user_password = request.form['user_password']
        
        if not user_login or not user_password:
            flash('Login et mot de passe requis.', 'error')
            return render_template('login.html')
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Rechercher l'utilisateur par login (si il existe)
                cursor.execute("SELECT user_id, user_password, user_login, user_mail FROM user WHERE user_login = %s", 
                             (user_login,))
                user = cursor.fetchone()
                
                if user and bcrypt.checkpw(user_password.encode('utf-8'), user[1].encode('utf-8')):
                    # Authentification réussie
                    session['user_id'] = user[0]
                    session['user_login'] = user[2]
                    session['user_mail'] = user[3]
                    
                    # Mettre à jour la date de dernière connexion
                    cursor.execute("UPDATE user SET user_date_login = CURRENT_TIMESTAMP WHERE user_id = %s", 
                                 (user[0],))
                    connection.commit() # Commit pour enregistrer la mise à jour dans la base de données
                    
                    flash(f'Bienvenue {user[2]}!', 'success')
                    return redirect(url_for('profile'))
                else:
                    flash('Login ou mot de passe incorrect.', 'error')
                    
            except Error as e:
                flash(f'Erreur lors de la connexion: {e}', 'error')
            finally:
                cursor.close()
                connection.close()
        else:
            flash('Erreur de connexion à la base de données.', 'error')
    
    return render_template('login.html')

@app.route('/profile') # Route pour la page profil
@login_required
def profile():
    """Page profil utilisateur (accessible uniquement aux utilisateurs connectés)"""
    connection = get_db_connection()
    user_data = None
    
    if connection:
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT user_login, user_mail, user_compte_id, user_date_new, user_date_login 
                FROM user WHERE user_id = %s
            """, (session['user_id'],))
            user_data = cursor.fetchone()
        except Error as e:
            flash(f'Erreur lors de la récupération des données: {e}', 'error')
        finally:
            cursor.close()
            connection.close()
    
    return render_template('profile.html', user_data=user_data)

@app.route('/logout') # Route pour la déconnexion
@login_required
def logout():
    """Déconnexion - suppression de la session"""
    session.clear()
    flash('Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('home'))

@app.errorhandler(404) # Gestion des erreurs 404 (page non trouvée)
def page_not_found(error):
    """Gestion des erreurs 404"""
    return render_template('errors/404.html'), 404

if __name__ == '__main__': # Démarrage de l'application Flask

    app.run(debug=True)
