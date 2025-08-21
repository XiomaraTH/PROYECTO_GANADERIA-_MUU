from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app.admin import bp
from app.models import User, Animal, Species, Location, HealthRecord
from app.livestock.forms import SpeciesForm, LocationForm
from app import db
from sqlalchemy import func, desc
from datetime import datetime, timedelta

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Acceso denegado. Solo administradores.', 'error')
            return redirect(url_for('livestock.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    # System-wide statistics
    total_users = User.query.count()
    total_animals = Animal.query.count()
    total_species = Species.query.count()
    total_locations = Location.query.count()
    
    # Recent users (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    new_users = User.query.filter(User.created_at >= thirty_days_ago).count()
    
    # Most active users
    top_users = db.session.query(
        User.first_name,
        User.last_name,
        User.username,
        func.count(Animal.id).label('animal_count')
    ).join(Animal).group_by(User.id).order_by(desc('animal_count')).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_animals=total_animals,
                         total_species=total_species,
                         total_locations=total_locations,
                         new_users=new_users,
                         top_users=top_users)

@bp.route('/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    
    query = User.query
    
    if search:
        query = query.filter(
            (User.username.contains(search)) |
            (User.first_name.contains(search)) |
            (User.last_name.contains(search)) |
            (User.email.contains(search))
        )
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/users.html', users=users, search=search)

@bp.route('/user/<int:id>/toggle_status', methods=['POST'])
@login_required
@admin_required
def toggle_user_status(id):
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        flash('No puedes desactivar tu propia cuenta', 'error')
        return redirect(url_for('admin.users'))
    
    user.is_active = not user.is_active
    
    try:
        db.session.commit()
        status = 'activado' if user.is_active else 'desactivado'
        flash(f'Usuario {user.username} {status} exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al cambiar el estado del usuario', 'error')
    
    return redirect(url_for('admin.users'))

@bp.route('/user/<int:id>/make_admin', methods=['POST'])
@login_required
@admin_required
def make_admin(id):
    user = User.query.get_or_404(id)
    
    user.role = 'admin' if user.role != 'admin' else 'user'
    
    try:
        db.session.commit()
        role = 'administrador' if user.role == 'admin' else 'usuario'
        flash(f'{user.username} ahora es {role}', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al cambiar el rol del usuario', 'error')
    
    return redirect(url_for('admin.users'))

@bp.route('/species')
@login_required
@admin_required
def species():
    species_list = Species.query.order_by(Species.name).all()
    return render_template('admin/species.html', species_list=species_list)

@bp.route('/species/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_species():
    form = SpeciesForm()
    
    if form.validate_on_submit():
        species = Species.query.filter_by(name=form.name.data).first()
        if species:
            flash('Ya existe una especie con ese nombre', 'error')
            return render_template('admin/add_species.html', form=form)
        
        species = Species(
            name=form.name.data,
            icon=form.icon.data or '🐾'
        )
        
        try:
            db.session.add(species)
            db.session.commit()
            flash(f'Especie {species.name} agregada exitosamente', 'success')
            return redirect(url_for('admin.species'))
        except Exception as e:
            db.session.rollback()
            flash('Error al agregar la especie', 'error')
    
    return render_template('admin/add_species.html', form=form)

@bp.route('/species/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_species(id):
    species = Species.query.get_or_404(id)
    form = SpeciesForm(obj=species)
    
    if form.validate_on_submit():
        existing_species = Species.query.filter(
            Species.name == form.name.data,
            Species.id != id
        ).first()
        
        if existing_species:
            flash('Ya existe otra especie con ese nombre', 'error')
            return render_template('admin/edit_species.html', form=form, species=species)
        
        species.name = form.name.data
        species.icon = form.icon.data or '🐾'
        
        try:
            db.session.commit()
            flash(f'Especie {species.name} actualizada exitosamente', 'success')
            return redirect(url_for('admin.species'))
        except Exception as e:
            db.session.rollback()
            flash('Error al actualizar la especie', 'error')
    
    return render_template('admin/edit_species.html', form=form, species=species)

@bp.route('/species/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_species(id):
    species = Species.query.get_or_404(id)
    
    # Check if species has animals
    if species.animals:
        flash(f'No se puede eliminar la especie {species.name} porque tiene animales asociados', 'error')
        return redirect(url_for('admin.species'))
    
    try:
        db.session.delete(species)
        db.session.commit()
        flash(f'Especie {species.name} eliminada exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar la especie', 'error')
    
    return redirect(url_for('admin.species'))

@bp.route('/locations')
@login_required
@admin_required
def locations():
    locations_list = Location.query.order_by(Location.name).all()
    return render_template('admin/locations.html', locations_list=locations_list)

@bp.route('/locations/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_location():
    form = LocationForm()
    
    if form.validate_on_submit():
        location = Location.query.filter_by(name=form.name.data).first()
        if location:
            flash('Ya existe una ubicación con ese nombre', 'error')
            return render_template('admin/add_location.html', form=form)
        
        location = Location(
            name=form.name.data,
            description=form.description.data
        )
        
        try:
            db.session.add(location)
            db.session.commit()
            flash(f'Ubicación {location.name} agregada exitosamente', 'success')
            return redirect(url_for('admin.locations'))
        except Exception as e:
            db.session.rollback()
            flash('Error al agregar la ubicación', 'error')
    
    return render_template('admin/add_location.html', form=form)

@bp.route('/locations/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_location(id):
    location = Location.query.get_or_404(id)
    form = LocationForm(obj=location)
    
    if form.validate_on_submit():
        existing_location = Location.query.filter(
            Location.name == form.name.data,
            Location.id != id
        ).first()
        
        if existing_location:
            flash('Ya existe otra ubicación con ese nombre', 'error')
            return render_template('admin/edit_location.html', form=form, location=location)
        
        location.name = form.name.data
        location.description = form.description.data
        
        try:
            db.session.commit()
            flash(f'Ubicación {location.name} actualizada exitosamente', 'success')
            return redirect(url_for('admin.locations'))
        except Exception as e:
            db.session.rollback()
            flash('Error al actualizar la ubicación', 'error')
    
    return render_template('admin/edit_location.html', form=form, location=location)

@bp.route('/locations/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_location(id):
    location = Location.query.get_or_404(id)
    
    # Check if location has animals
    if location.animals:
        flash(f'No se puede eliminar la ubicación {location.name} porque tiene animales asociados', 'error')
        return redirect(url_for('admin.locations'))
    
    try:
        db.session.delete(location)
        db.session.commit()
        flash(f'Ubicación {location.name} eliminada exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar la ubicación', 'error')
    
    return redirect(url_for('admin.locations'))

@bp.route('/reports')
@login_required
@admin_required
def reports():
    # Generate various reports
    
    # Animals by species
    species_report = db.session.query(
        Species.name,
        Species.icon,
        func.count(Animal.id).label('count')
    ).outerjoin(Animal).group_by(Species.id).all()
    
    # Animals by health status
    health_report = db.session.query(
        Animal.health_status,
        func.count(Animal.id).label('count')
    ).group_by(Animal.health_status).all()
    
    # Users with most animals
    user_report = db.session.query(
        User.first_name,
        User.last_name,
        func.count(Animal.id).label('count')
    ).outerjoin(Animal).group_by(User.id).order_by(desc('count')).limit(10).all()
    
    # Monthly registrations (last 12 months)
    twelve_months_ago = datetime.utcnow() - timedelta(days=365)
    monthly_report = db.session.query(
        func.strftime('%Y-%m', Animal.created_at).label('month'),
        func.count(Animal.id).label('count')
    ).filter(
        Animal.created_at >= twelve_months_ago
    ).group_by(func.strftime('%Y-%m', Animal.created_at)).all()
    
    return render_template('admin/reports.html',
                         species_report=species_report,
                         health_report=health_report,
                         user_report=user_report,
                         monthly_report=monthly_report)

@bp.route('/api/system-stats')
@login_required
@admin_required
def system_stats():
    """API endpoint for admin dashboard statistics"""
    
    # Basic counts
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    total_animals = Animal.query.count()
    
    # Health distribution
    health_stats = db.session.query(
        Animal.health_status,
        func.count(Animal.id).label('count')
    ).group_by(Animal.health_status).all()
    
    # User growth (last 12 months)
    twelve_months_ago = datetime.utcnow() - timedelta(days=365)
    user_growth = db.session.query(
        func.strftime('%Y-%m', User.created_at).label('month'),
        func.count(User.id).label('count')
    ).filter(
        User.created_at >= twelve_months_ago
    ).group_by(func.strftime('%Y-%m', User.created_at)).all()
    
    return jsonify({
        'users': {
            'total': total_users,
            'active': active_users,
            'inactive': total_users - active_users
        },
        'animals': total_animals,
        'health_distribution': [
            {'status': stat.health_status, 'count': stat.count}
            for stat in health_stats
        ],
        'user_growth': [
            {'month': stat.month, 'count': stat.count}
            for stat in user_growth
        ]
    })