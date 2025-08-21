from flask import Blueprint

bp = Blueprint('livestock', __name__)

from app.livestock import routes  # Importar rutas después de crear el blueprint