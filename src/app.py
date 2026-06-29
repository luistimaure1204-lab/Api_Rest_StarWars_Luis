import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_cors import CORS
from models import db, User, Character, Planet, Favorite

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)

@app.route('/')
def sitemap():
    return jsonify({"mensaje": "API de StarWars iniciada."}), 200


# [GET] /people Listar todos los registros de people
@app.route('/people', methods=['GET'])
def get_people():
    people_query = Character.query.all()
    all_people = list(map(lambda x: x.serialize(), people_query))
    return jsonify(all_people), 200

# [GET] /people/<int:people_id> Muestra un solo personaje
@app.route('/people/<int:people_id>', methods=['GET'])
def get_person(people_id):
    person = Character.query.get(people_id)
    if person is None:
        return jsonify({'msg':'Personaje no encontrado'}), 404
    return jsonify(person.serialize()), 200

@app.route('/planets', methods=['GET'])
def get_planets():
    planets_query = Planet.query.all()
    all_planets = list(map(lambda x: x.serialize(), planets_query))
    return jsonify(all_planets), 200

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({'msg':'Planeta no encontrado'}), 404
    return jsonify(planet.serialize()), 200

@app.route('/users', methods=['GET'])
def get_users():
    users_query = User.query.all()
    all_users = list(map(lambda x: x.serialize(), users_query))
    return jsonify(all_users), 200

@app.route('/user/favorites/<int:user_id>', methods=['GET'])
def get_user_favorites(user_id):
    # Verificamos si el usuario existe
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg':'Usuario no encontrado'}), 404
        
    favorites_query = Favorite.query.filter_by(user_id=user_id).all()
    all_favorites = list(map(lambda x: x.serialize(), favorites_query))
    return jsonify(all_favorites), 200

@app.route('/favorite/planet/<int:planet_id>/<int:user_id>', methods=['POST'])
def add_favorite_planet(planet_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg':'Usuario no encontrado'}), 404
        
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({'msg':'Planeta no encontrado'}), 404

    exist = Favorite.query.filter_by(user_id=user_id, planet_id=planet_id).first()
    if exist:
        return jsonify({"msg": "Este planeta ya está en favoritos de este usuario"}), 400

    new_fav = Favorite(user_id=user_id, planet_id=planet_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Planeta añadido a favoritos"}), 201

@app.route('/favorite/people/<int:people_id>/<int:user_id>', methods=['POST'])
def add_favorite_person(people_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg':'Usuario no encontrado'}), 404
        
    person = Character.query.get(people_id)
    if person is None:
        return jsonify({'msg':'Personaje no encontrado'}), 404

    exist = Favorite.query.filter_by(user_id=user_id, character_id=people_id).first()
    if exist:
        return jsonify({"msg": "Este personaje ya está en favoritos de este usuario"}), 400

    new_fav = Favorite(user_id=user_id, character_id=people_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Personaje añadido a favoritos"}), 201

@app.route('/favorite/planet/<int:planet_id>/<int:user_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id, user_id):
    favorite = Favorite.query.filter_by(user_id=user_id, planet_id=planet_id).first()
    if favorite is None:
        return jsonify({'msg':'Favorito no encontrado'}), 404
        
    db.session.delete(favorite)
    db.session.commit()
    return jsonify({"msg": "Planeta eliminado de favoritos"}), 200

@app.route('/favorite/people/<int:people_id>/<int:user_id>', methods=['DELETE'])
def delete_favorite_person(people_id, user_id):
    favorite = Favorite.query.filter_by(user_id=user_id, character_id=people_id).first()
    if favorite is None:
        return jsonify({'msg':'Favorito no encontrado'}), 404
        
    db.session.delete(favorite)
    db.session.commit()
    return jsonify({"msg": "Personaje eliminado de favoritos"}), 200


if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)