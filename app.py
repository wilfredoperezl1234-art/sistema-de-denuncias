from flask import Flask, render_template, request, redirect, url_for,session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "mi_clave_secreta" 


app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://postgres:root@localhost:5432/sistema_denuncia"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(100), unique=True, nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(255), nullable=False)


class Denuncia(db.Model):
    __tablename__ = "denuncias"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    categoria = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    direccion = db.Column(db.String(200))
    estado = db.Column(db.String(30), default="Pendiente")
    fecha = db.Column(db.DateTime, server_default=db.func.now())

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )  


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/registro", methods=["GET", "POST"])
def registro():

    if request.method == "POST":

        nombre = request.form["nombre"]
        correo = request.form["correo"]
        telefono = request.form["telefono"]
        password = request.form["password"]

        usuario = Usuario(
            nombre=nombre,
            correo=correo,
            telefono=telefono,
            password=password
        )

        db.session.add(usuario)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("registro.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        print("se recibio el formulario")
        print(request.form)

        correo = request.form["correo"].strip()
        password = request.form["password"].strip()

        usuario = Usuario.query.filter_by(correo=correo).first()

        if usuario is None:
            return "El correo no existe."

        if usuario.password != password:
            return "La contraseña es incorrecta."
        session ["usuario"] = usuario.nombre

        return redirect(url_for("dashboard"))

    return render_template("login.html")
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/mis_denuncias")
def mis_denuncias():

    denuncias = Denuncia.query.all()

    return render_template(
        "mis_denuncias.html",
        denuncias=denuncias
    )
@app.route("/editar_denuncia/<int:id>", methods=["GET", "POST"])
def editar_denuncia(id):

    denuncia = Denuncia.query.get_or_404(id)

    if request.method == "POST":

        denuncia.titulo = request.form["titulo"]
        denuncia.categoria = request.form["categoria"]
        denuncia.descripcion = request.form["descripcion"]
        denuncia.direccion = request.form["direccion"]
        denuncia.estado = request.form["estado"]

        db.session.commit()

        return redirect(url_for("mis_denuncias"))

    return render_template(
        "editar_denuncia.html",
        denuncia=denuncia
    )
@app.route("/eliminar_denuncia/<int:id>")
def eliminar_denuncia(id):

    denuncia = Denuncia.query.get_or_404(id)

    db.session.delete(denuncia)
    db.session.commit()

    return redirect(url_for("mis_denuncias"))

@app.route("/cerrar_sesion")
def cerrar_sesion():

    session.clear()

    return redirect(url_for("inicio"))

@app.route("/registrar_denuncia", methods=["GET", "POST"])
def registrar_denuncia():

    if request.method == "POST":

        titulo = request.form["titulo"]
        categoria = request.form["categoria"]
        descripcion = request.form["descripcion"]
        direccion = request.form["direccion"]

        denuncia = Denuncia(
            titulo=titulo,
            categoria=categoria,
            descripcion=descripcion,
            direccion=direccion,
            usuario_id=1
        )

        db.session.add(denuncia)
        db.session.commit()

        return redirect(url_for("dashboard"))

    return render_template("registrar_denuncia.html")  





with app.app_context():
    db.create_all()
    print("base de datos creada correctamente")
if __name__ == "__main__":
    app.run(debug=True)

