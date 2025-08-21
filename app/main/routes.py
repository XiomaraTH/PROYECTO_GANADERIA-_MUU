from flask import render_template, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app.main import bp
from app.models import Animal, Species, Location, HealthRecord, User
from app import db
from sqlalchemy import func, desc
from datetime import datetime, timedelta

@bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('livestock.dashboard'))
    return render_template('index.html')

@bp.route('/dashboard')
@login_required
def dashboard():
    return redirect(url_for('livestock.dashboard'))

@bp.route('/api/dashboard-stats')
@login_required
def dashboard_stats():
    """API endpoint for dashboard statistics"""
    
    # Base query for user's animals
    base_query = Animal.query.filter_by(user_id=current_user.id)
    
    # Total animals
    total_animals = base_query.count()
    
    # Animals by health status
    healthy = base_query.filter_by(health_status='Saludable').count()
    sick = base_query.filter_by(health_status='Enfermo').count()
    pregnant = base_query.filter_by(health_status='Preñada').count()
    
    # Animals by species
    species_stats = db.session.query(
        Species.name, 
        Species.icon,
        func.count(Animal.id).label('count')
    ).join(Animal).filter(
        Animal.user_id == current_user.id
    ).group_by(Species.id).all()
    
    # Recent animals (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_animals = base_query.filter(
        Animal.created_at >= thirty_days_ago
    ).count()
    
    # Upcoming health records
    upcoming_health = db.session.query(HealthRecord).join(Animal).filter(
        Animal.user_id == current_user.id,
        HealthRecord.next_date.isnot(None),
        HealthRecord.next_date >= datetime.utcnow().date(),
        HealthRecord.next_date <= datetime.utcnow().date() + timedelta(days=30)
    ).count()
    
    return jsonify({
        'total_animals': total_animals,
        'healthy': healthy,
        'sick': sick,
        'pregnant': pregnant,
        'recent_animals': recent_animals,
        'upcoming_health': upcoming_health,
        'species_stats': [
            {'name': stat.name, 'icon': stat.icon, 'count': stat.count}
            for stat in species_stats
        ],
        'health_percentage': round((healthy / total_animals * 100) if total_animals > 0 else 0, 1)
    })