from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired()], 
                          render_kw={"placeholder": "Ingresa tu usuario", "class": "form-control"})
    password = PasswordField('Contraseña', validators=[DataRequired()],
                           render_kw={"placeholder": "Ingresa tu contraseña", "class": "form-control"})
    remember_me = BooleanField('Recordarme')

class RegistrationForm(FlaskForm):
    first_name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=50)],
                           render_kw={"placeholder": "Tu nombre", "class": "form-control"})
    last_name = StringField('Apellido', validators=[DataRequired(), Length(min=2, max=50)],
                          render_kw={"placeholder": "Tu apellido", "class": "form-control"})
    username = StringField('Usuario', validators=[DataRequired(), Length(min=4, max=20)],
                         render_kw={"placeholder": "Nombre de usuario", "class": "form-control"})
    email = StringField('Email', validators=[DataRequired(), Email()],
                       render_kw={"placeholder": "tu@email.com", "class": "form-control"})
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)],
                           render_kw={"placeholder": "Mínimo 6 caracteres", "class": "form-control"})
    password2 = PasswordField('Confirmar Contraseña', 
                            validators=[DataRequired(), EqualTo('password')],
                            render_kw={"placeholder": "Confirma tu contraseña", "class": "form-control"})

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Este nombre de usuario ya está en uso. Elige otro.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Este email ya está registrado.')

class EditProfileForm(FlaskForm):
    first_name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=50)],
                           render_kw={"class": "form-control"})
    last_name = StringField('Apellido', validators=[DataRequired(), Length(min=2, max=50)],
                          render_kw={"class": "form-control"})
    email = StringField('Email', validators=[DataRequired(), Email()],
                       render_kw={"class": "form-control"})

    def __init__(self, original_email, *args, **kwargs):
        super(EditProfileForm, self).__init__(*args, **kwargs)
        self.original_email = original_email

    def validate_email(self, email):
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Este email ya está registrado.')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Contraseña Actual', validators=[DataRequired()],
                                   render_kw={"class": "form-control"})
    new_password = PasswordField('Nueva Contraseña', validators=[DataRequired(), Length(min=6)],
                               render_kw={"class": "form-control"})
    new_password2 = PasswordField('Confirmar Nueva Contraseña', 
                                validators=[DataRequired(), EqualTo('new_password')],
                                render_kw={"class": "form-control"})