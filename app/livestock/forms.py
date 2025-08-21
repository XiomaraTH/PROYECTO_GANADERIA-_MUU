from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, FloatField, TextAreaField, IntegerField
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from app.models import Species, Location

class AnimalForm(FlaskForm):
    name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)],
                      render_kw={"placeholder": "Nombre del animal", "class": "form-control"})
    
    tag = StringField('Etiqueta/ID', validators=[DataRequired(), Length(min=3, max=50)],
                     render_kw={"placeholder": "Ej: COW-001, PIG-001", "class": "form-control"})
    
    species_id = SelectField('Especie', coerce=int, validators=[DataRequired()],
                            render_kw={"class": "form-select"})
    
    breed = StringField('Raza', validators=[Optional(), Length(max=100)],
                       render_kw={"placeholder": "Holstein, Yorkshire, etc.", "class": "form-control"})
    
    gender = SelectField('Género', 
                        choices=[('Macho', 'Macho'), ('Hembra', 'Hembra')],
                        validators=[DataRequired()],
                        render_kw={"class": "form-select"})
    
    birth_date = DateField('Fecha de Nacimiento', validators=[Optional()],
                          render_kw={"class": "form-control"})
    
    weight = FloatField('Peso (kg)', validators=[Optional(), NumberRange(min=0)],
                       render_kw={"placeholder": "0.0", "class": "form-control", "step": "0.1"})
    
    health_status = SelectField('Estado de Salud',
                               choices=[
                                   ('Saludable', 'Saludable'),
                                   ('Enfermo', 'Enfermo'),
                                   ('Preñada', 'Preñada')
                               ],
                               default='Saludable',
                               validators=[DataRequired()],
                               render_kw={"class": "form-select"})
    
    location_id = SelectField('Ubicación', coerce=int, validators=[Optional()],
                             render_kw={"class": "form-select"})
    
    notes = TextAreaField('Notas', validators=[Optional(), Length(max=500)],
                         render_kw={"placeholder": "Información adicional...", 
                                   "class": "form-control", "rows": "3"})

    def __init__(self, *args, **kwargs):
        super(AnimalForm, self).__init__(*args, **kwargs)
        # Populate species choices
        self.species_id.choices = [(0, 'Seleccionar especie')] + \
                                 [(s.id, s.name) for s in Species.query.all()]
        # Populate location choices
        self.location_id.choices = [(0, 'Sin ubicación específica')] + \
                                  [(l.id, l.name) for l in Location.query.all()]

class HealthRecordForm(FlaskForm):
    record_type = SelectField('Tipo de Registro',
                             choices=[
                                 ('Vacuna', 'Vacuna'),
                                 ('Tratamiento', 'Tratamiento'),
                                 ('Revisión', 'Revisión General'),
                                 ('Desparasitación', 'Desparasitación'),
                                 ('Vitaminas', 'Vitaminas/Suplementos'),
                                 ('Cirugía', 'Cirugía'),
                                 ('Otro', 'Otro')
                             ],
                             validators=[DataRequired()],
                             render_kw={"class": "form-select"})
    
    description = TextAreaField('Descripción', validators=[DataRequired(), Length(min=5, max=500)],
                               render_kw={"placeholder": "Describe el procedimiento, medicamento, etc.", 
                                         "class": "form-control", "rows": "3"})
    
    date = DateField('Fecha', validators=[DataRequired()],
                    render_kw={"class": "form-control"})
    
    veterinarian = StringField('Veterinario', validators=[Optional(), Length(max=100)],
                              render_kw={"placeholder": "Nombre del veterinario", "class": "form-control"})
    
    cost = FloatField('Costo', validators=[Optional(), NumberRange(min=0)],
                     render_kw={"placeholder": "0.0", "class": "form-control", "step": "0.01"})
    
    next_date = DateField('Próxima Fecha', validators=[Optional()],
                         render_kw={"class": "form-control"})

class LocationForm(FlaskForm):
    name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=100)],
                      render_kw={"placeholder": "Ej: Potrero A, Corral Principal", "class": "form-control"})
    
    description = TextAreaField('Descripción', validators=[Optional(), Length(max=300)],
                               render_kw={"placeholder": "Descripción de la ubicación...", 
                                         "class": "form-control", "rows": "3"})

class SpeciesForm(FlaskForm):
    name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=50)],
                      render_kw={"placeholder": "Ej: Bovino, Porcino, Ovino", "class": "form-control"})
    
    icon = StringField('Icono', validators=[Optional(), Length(max=50)],
                      render_kw={"placeholder": "🐄", "class": "form-control"})

class SearchForm(FlaskForm):
    search = StringField('Buscar', validators=[Optional()],
                        render_kw={"placeholder": "Buscar por nombre o etiqueta...", 
                                  "class": "form-control"})
    
    species_id = SelectField('Especie', coerce=int, validators=[Optional()],
                            render_kw={"class": "form-select"})
    
    health_status = SelectField('Estado de Salud',
                               choices=[('', 'Todos los estados')] + [
                                   ('Saludable', 'Saludable'),
                                   ('Enfermo', 'Enfermo'),
                                   ('Preñada', 'Preñada')
                               ],
                               validators=[Optional()],
                               render_kw={"class": "form-select"})
    
    location_id = SelectField('Ubicación', coerce=int, validators=[Optional()],
                             render_kw={"class": "form-select"})

    def __init__(self, *args, **kwargs):
        super(SearchForm, self).__init__(*args, **kwargs)
        # Populate species choices
        self.species_id.choices = [(0, 'Todas las especies')] + \
                                 [(s.id, s.name) for s in Species.query.all()]
        # Populate location choices
        self.location_id.choices = [(0, 'Todas las ubicaciones')] + \
                                  [(l.id, l.name) for l in Location.query.all()]