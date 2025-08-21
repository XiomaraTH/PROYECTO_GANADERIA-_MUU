from flask import Blueprint

bp = Blueprint('main', __name__, template_folder='templates')

from app.main import routes  # Importar rutas después de crear el blueprint