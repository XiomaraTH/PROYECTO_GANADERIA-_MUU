from flask import Blueprint

bp = Blueprint('admin', __name__)

from app.admin import routes  # Importar rutas después de crear el blueprint