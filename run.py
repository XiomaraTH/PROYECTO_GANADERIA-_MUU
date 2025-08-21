from app import create_app, db
from app.models import User, Species, Location, Animal, HealthRecord

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Species': Species,
        'Location': Location,
        'Animal': Animal,
        'HealthRecord': HealthRecord
    }

def init_db():
    """Initialize database with default data"""
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Add default species if they don't exist
        default_species = [
            {'name': 'Bovino', 'icon': '🐄'},
            {'name': 'Porcino', 'icon': '🐷'},
            {'name': 'Ovino', 'icon': '🐑'},
            {'name': 'Caprino', 'icon': '🐐'},
            {'name': 'Equino', 'icon': '🐎'},
            {'name': 'Avícola', 'icon': '🐓'}
        ]
        
        for species_data in default_species:
            species = Species.query.filter_by(name=species_data['name']).first()
            if not species:
                species = Species(name=species_data['name'], icon=species_data['icon'])
                db.session.add(species)
        
        # Add default locations if they don't exist
        default_locations = [
            {'name': 'Potrero A', 'description': 'Potrero principal para pastoreo'},
            {'name': 'Potrero B', 'description': 'Potrero secundario'},
            {'name': 'Corral Principal', 'description': 'Corral para manejo diario'},
            {'name': 'Corral de Cuarentena', 'description': 'Área de aislamiento'},
            {'name': 'Establo', 'description': 'Refugio techado'}
        ]
        
        for location_data in default_locations:
            location = Location.query.filter_by(name=location_data['name']).first()
            if not location:
                location = Location(name=location_data['name'], description=location_data['description'])
                db.session.add(location)
        
        # Create admin user if it doesn't exist
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@ganacontrol.com',
                first_name='Administrador',
                last_name='Sistema',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
        
        try:
            db.session.commit()
            print("Base de datos inicializada exitosamente!")
        except Exception as e:
            db.session.rollback()
            print(f"Error al inicializar la base de datos: {e}")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'init-db':
        init_db()
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)