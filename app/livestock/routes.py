from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.livestock import bp
from app.livestock.forms import AnimalForm, HealthRecordForm, SearchForm
from app.models import Animal, Species, Location, HealthRecord, User
from app import db
from sqlalchemy import or_, func, desc
from datetime import datetime, timedelta

@bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('livestock/dashboard.html')

@bp.route('/animals')
@login_required
def animals():
    page = request.args.get('page', 1, type=int)
    search_form = SearchForm()
    
    # Base query
    query = Animal.query.filter_by(user_id=current_user.id)
    
    # Apply filters
    if request.args.get('search'):
        search_term = request.args.get('search')
        query = query.filter(or_(
            Animal.name.contains(search_term),
            Animal.tag.contains(search_term)
        ))
    
    if request.args.get('species_id') and int(request.args.get('species_id')) > 0:
        query = query.filter_by(species_id=request.args.get('species_id'))
    
    if request.args.get('health_status'):
        query = query.filter_by(health_status=request.args.get('health_status'))
    
    if request.args.get('location_id') and int(request.args.get('location_id')) > 0:
        query = query.filter_by(location_id=request.args.get('location_id'))
    
    # Pagination
    animals = query.order_by(Animal.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('livestock/animals.html', animals=animals, search_form=search_form)

@bp.route('/animal/add', methods=['GET', 'POST'])
@login_required
def add_animal():
    form = AnimalForm()
    
    if form.validate_on_submit():
        # Check if tag already exists for this user
        existing_animal = Animal.query.filter_by(
            tag=form.tag.data,
            user_id=current_user.id
        ).first()
        
        if existing_animal:
            flash('Ya existe un animal con esa etiqueta/ID', 'error')
            return render_template('livestock/add_animal.html', form=form)
        
        animal = Animal(
            name=form.name.data,
            tag=form.tag.data.upper(),
            species_id=form.species_id.data,
            breed=form.breed.data,
            gender=form.gender.data,
            birth_date=form.birth_date.data,
            weight=form.weight.data,
            health_status=form.health_status.data,
            location_id=form.location_id.data if form.location_id.data > 0 else None,
            notes=form.notes.data,
            user_id=current_user.id
        )
        
        try:
            db.session.add(animal)
            db.session.commit()
            flash(f'Animal {animal.name} registrado exitosamente', 'success')
            return redirect(url_for('livestock.animals'))
        except Exception as e:
            db.session.rollback()
            flash('Error al registrar el animal', 'error')
    
    return render_template('livestock/add_animal.html', form=form)

@bp.route('/animal/<int:id>')
@login_required
def view_animal(id):
    animal = Animal.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    # Get health records
    health_records = HealthRecord.query.filter_by(animal_id=id).order_by(
        HealthRecord.date.desc()
    ).all()
    
    return render_template('livestock/view_animal.html', animal=animal, health_records=health_records)

@bp.route('/animal/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_animal(id):
    animal = Animal.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    form = AnimalForm(obj=animal)
    
    if form.validate_on_submit():
        # Check if tag already exists for another animal
        existing_animal = Animal.query.filter(
            Animal.tag == form.tag.data,
            Animal.user_id == current_user.id,
            Animal.id != id
        ).first()
        
        if existing_animal:
            flash('Ya existe otro animal con esa etiqueta/ID', 'error')
            return render_template('livestock/edit_animal.html', form=form, animal=animal)
        
        animal.name = form.name.data
        animal.tag = form.tag.data.upper()
        animal.species_id = form.species_id.data
        animal.breed = form.breed.data
        animal.gender = form.gender.data
        animal.birth_date = form.birth_date.data
        animal.weight = form.weight.data
        animal.health_status = form.health_status.data
        animal.location_id = form.location_id.data if form.location_id.data > 0 else None
        animal.notes = form.notes.data
        animal.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            flash(f'Animal {animal.name} actualizado exitosamente', 'success')
            return redirect(url_for('livestock.view_animal', id=animal.id))
        except Exception as e:
            db.session.rollback()
            flash('Error al actualizar el animal', 'error')
    
    return render_template('livestock/edit_animal.html', form=form, animal=animal)

@bp.route('/animal/<int:id>/delete', methods=['POST'])
@login_required
def delete_animal(id):
    animal = Animal.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    try:
        db.session.delete(animal)
        db.session.commit()
        flash(f'Animal {animal.name} eliminado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar el animal', 'error')
    
    return redirect(url_for('livestock.animals'))

@bp.route('/animal/<int:id>/health/add', methods=['GET', 'POST'])
@login_required
def add_health_record(id):
    animal = Animal.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    form = HealthRecordForm()
    
    if form.validate_on_submit():
        health_record = HealthRecord(
            animal_id=id,
            record_type=form.record_type.data,
            description=form.description.data,
            date=form.date.data,
            veterinarian=form.veterinarian.data,
            cost=form.cost.data,
            next_date=form.next_date.data,
            user_id=current_user.id
        )
        
        try:
            db.session.add(health_record)
            db.session.commit()
            flash('Registro de salud agregado exitosamente', 'success')
            return redirect(url_for('livestock.view_animal', id=id))
        except Exception as e:
            db.session.rollback()
            flash('Error al agregar el registro de salud', 'error')
    
    return render_template('livestock/add_health_record.html', form=form, animal=animal)

@bp.route('/health_record/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_health_record(id):
    health_record = HealthRecord.query.join(Animal).filter(
        HealthRecord.id == id,
        Animal.user_id == current_user.id
    ).first_or_404()
    
    form = HealthRecordForm(obj=health_record)
    
    if form.validate_on_submit():
        health_record.record_type = form.record_type.data
        health_record.description = form.description.data
        health_record.date = form.date.data
        health_record.veterinarian = form.veterinarian.data
        health_record.cost = form.cost.data
        health_record.next_date = form.next_date.data
        
        try:
            db.session.commit()
            flash('Registro de salud actualizado exitosamente', 'success')
            return redirect(url_for('livestock.view_animal', id=health_record.animal_id))
        except Exception as e:
            db.session.rollback()
            flash('Error al actualizar el registro de salud', 'error')
    
    return render_template('livestock/edit_health_record.html', form=form, health_record=health_record)

@bp.route('/health_record/<int:id>/delete', methods=['POST'])
@login_required
def delete_health_record(id):
    health_record = HealthRecord.query.join(Animal).filter(
        HealthRecord.id == id,
        Animal.user_id == current_user.id
    ).first_or_404()
    
    animal_id = health_record.animal_id
    
    try:
        db.session.delete(health_record)
        db.session.commit()
        flash('Registro de salud eliminado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar el registro de salud', 'error')
    
    return redirect(url_for('livestock.view_animal', id=animal_id))

@bp.route('/api/dashboard-data')
@login_required
def dashboard_data():
    """API endpoint for dashboard charts and statistics"""
    
    # Base query for user's animals
    base_query = Animal.query.filter_by(user_id=current_user.id)
    
    # Basic stats
    total_animals = base_query.count()
    healthy = base_query.filter_by(health_status='Saludable').count()
    sick = base_query.filter_by(health_status='Enfermo').count()
    pregnant = base_query.filter_by(health_status='Preñada').count()
    
    # Animals by species with icons
    species_data = db.session.query(
        Species.name,
        Species.icon,
        func.count(Animal.id).label('count')
    ).join(Animal).filter(
        Animal.user_id == current_user.id
    ).group_by(Species.id, Species.name, Species.icon).all()
    
    # Recent animals (last 6 months by month)
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    monthly_data = db.session.query(
        func.strftime('%Y-%m', Animal.created_at).label('month'),
        func.count(Animal.id).label('count')
    ).filter(
        Animal.user_id == current_user.id,
        Animal.created_at >= six_months_ago
    ).group_by(func.strftime('%Y-%m', Animal.created_at)).all()
    
    # Upcoming health appointments (next 30 days)
    today = datetime.utcnow().date()
    next_month = today + timedelta(days=30)
    
    upcoming_health = db.session.query(HealthRecord).join(Animal).filter(
        Animal.user_id == current_user.id,
        HealthRecord.next_date.isnot(None),
        HealthRecord.next_date >= today,
        HealthRecord.next_date <= next_month
    ).order_by(HealthRecord.next_date).limit(5).all()
    
    return jsonify({
        'stats': {
            'total': total_animals,
            'healthy': healthy,
            'sick': sick,
            'pregnant': pregnant,
            'health_percentage': round((healthy / total_animals * 100) if total_animals > 0 else 0, 1)
        },
        'species_chart': [
            {
                'name': species.name,
                'count': species.count,
                'icon': species.icon
            } for species in species_data
        ],
        'monthly_chart': [
            {
                'month': month_data.month,
                'count': month_data.count
            } for month_data in monthly_data
        ],
        'upcoming_health': [
            {
                'animal_name': record.animal.name,
                'animal_tag': record.animal.tag,
                'type': record.record_type,
                'date': record.next_date.strftime('%Y-%m-%d'),
                'days_until': (record.next_date - today).days
            } for record in upcoming_health
        ]
    })