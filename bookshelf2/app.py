from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
import math

app = Flask(__name__)
app.secret_key = "secret123"  # Comme sur ta photo

# Database Manga
books = [
    {"id": 1, "title": "One Piece", "author": "Eiichiro Oda", "year": 1997},
    {"id": 2, "title": "Naruto", "author": "Masashi Kishimoto", "year": 1999},
    {"id": 3, "title": "L'Attaque des Titans", "author": "Hajime Isayama", "year": 2009},
    {"id": 4, "title": "Sword Art Online", "author": "Reki Kawahara", "year": 2009},
    {"id": 5, "title": "Dragon Ball", "author": "Akira Toriyama", "year": 1984},
    {"id": 6, "title": "Death Note", "author": "Tsugumi Ohba", "year": 2003},
    {"id": 7, "title": "Kaiju No. 8", "author": "Naoya Matsumoto", "year": 2020},
    {"id": 8, "title": "Jujutsu Kaisen", "author": "Gege Akutami", "year": 2018},
]

USER = {"username": "otaku", "password": "615"}

# --- ROUTES ---

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nom = request.form.get("username")
        mdp = request.form.get("password")
        if nom == USER["username"] and mdp == USER["password"]:
            session["user"] = nom
            flash("Connexion réussie !", "success")
            return redirect(url_for("list_books"))
        flash("Identifiants incorrects", "error")
    return render_template("login.html")

@app.route("/books")
def list_books():
    if "user" not in session: return redirect(url_for("login"))
    
    query = request.args.get('q', '').lower()
    filtered = [b for b in books if query in b['title'].lower() or query in b['author'].lower()]
    
    page = request.args.get('page', 1, type=int)
    per_page = 4
    total_pages = math.ceil(len(filtered) / per_page)
    items = filtered[(page-1)*per_page : page*per_page]

    return render_template("books.html", books=items, pages=total_pages, current=page, q=query)

@app.route("/book/<int:book_id>")
def detail(book_id):
    if "user" not in session: return redirect(url_for("login"))
    book = next((b for b in books if b['id'] == book_id), None)
    if not book: abort(404)
    return render_template("detail.html", book=book)

@app.route("/add_edit", methods=["GET", "POST"])
@app.route("/edit/<int:book_id>", methods=["GET", "POST"])
def add_edit(book_id=None):
    if "user" not in session: return redirect(url_for("login"))
    
    book = next((b for b in books if b['id'] == book_id), None) if book_id else None

    if request.method == "POST":
        title = request.form.get("title")
        author = request.form.get("author")
        year_str = request.form.get("year")
        
        try:
            year = int(year_str)
        except ValueError:
            flash("L'année doit être un nombre entier.", "error")
            return render_template("add_edit.html", book=book)
        
        if book: # Mode Edition
            book.update({"title": title, "author": author, "year": year})
        else: # Mode Ajout
            new_id = max([b['id'] for b in books]) + 1 if books else 1
            books.append({"id": new_id, "title": title, "author": author, "year": year})
            
        flash("Opération réussie !", "success")
        return redirect(url_for("list_books"))
        
    return render_template("add_edit.html", book=book)

@app.route("/delete/<int:book_id>")
def delete(book_id):
    if "user" not in session: return redirect(url_for("login"))
    global books
    books = [b for b in books if b['id'] != book_id]
    flash("Manga supprimé", "success")
    return redirect(url_for("list_books"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=True)