from flask import Blueprint, render_template, request, jsonify
from flask_login import current_user
from db import db
from db.models import workshops, gift_requests

lab9 = Blueprint('lab9', __name__)


@lab9.route('/lab9/')
def main():
    return render_template('lab9/lab9.html')


# Преобразование заявки в словарь
def gift_to_dict(gift):
    return {
        'id': gift.id,
        'user_id': gift.user_id,
        'workshop_id': gift.workshop_id,
        'workshop_name': gift.workshop.name,
        'name': gift.name,
        'quantity': gift.quantity,
        'is_public': gift.is_public,
        'is_owner': current_user.is_authenticated
                    and gift.user_id == current_user.id
    }


# Проверка данных заявки
def validate_gift(data):
    name = data.get('name')
    quantity = data.get('quantity')
    workshop_id = data.get('workshop_id')

    if not isinstance(name, str) or not name.strip():
        return 'Введите название подарка'

    if len(name.strip()) > 100:
        return 'Название подарка слишком длинное'

    if type(quantity) != int or not 1 <= quantity <= 4:
        return 'Количество подарков должно быть от 1 до 4'

    if type(workshop_id) != int or not workshops.query.get(workshop_id):
        return 'Выбранная мастерская не существует'

    return None


# 1. Получение списка мастерских
@lab9.route('/lab9/rest-api/workshops/', methods=['GET'])
def get_workshops():
    result = []

    for workshop in workshops.query.all():
        result.append({
            'id': workshop.id,
            'name': workshop.name
        })

    return jsonify(result)


# 2. Получение списка заявок
@lab9.route('/lab9/rest-api/gifts/', methods=['GET'])
def get_gifts():
    if current_user.is_authenticated:
        gifts = gift_requests.query.filter(
            db.or_(
                gift_requests.is_public == True,
                gift_requests.user_id == current_user.id
            )
        ).all()
    else:
        gifts = gift_requests.query.filter_by(
            is_public=True
        ).all()

    result = []

    for gift in gifts:
        result.append(gift_to_dict(gift))

    return jsonify(result)


# 3. Получение одной заявки
@lab9.route('/lab9/rest-api/gifts/<int:id>', methods=['GET'])
def get_gift(id):
    gift = gift_requests.query.get(id)

    if not gift:
        return {'error': 'Заявка не найдена'}, 404

    if not gift.is_public:
        if not current_user.is_authenticated:
            return {'error': 'Заявка не найдена'}, 404

        if gift.user_id != current_user.id:
            return {'error': 'Заявка не найдена'}, 404

    return gift_to_dict(gift)


# 4. Создание заявки
@lab9.route('/lab9/rest-api/gifts/', methods=['POST'])
def create_gift():
    if not current_user.is_authenticated:
        return {'error': 'Необходимо войти в систему'}, 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        data = {}

    error = validate_gift(data)

    if error:
        return {'error': error}, 400

    gift = gift_requests(
        user_id=current_user.id,
        workshop_id=data['workshop_id'],
        name=data['name'].strip(),
        quantity=data['quantity'],
        is_public=data.get('is_public') is True
    )

    db.session.add(gift)
    db.session.commit()

    return gift_to_dict(gift), 201


# 5. Редактирование заявки
@lab9.route('/lab9/rest-api/gifts/<int:id>', methods=['PUT'])
def update_gift(id):
    if not current_user.is_authenticated:
        return {'error': 'Необходимо войти в систему'}, 401

    gift = gift_requests.query.get(id)

    if not gift:
        return {'error': 'Заявка не найдена'}, 404

    if gift.user_id != current_user.id:
        if not gift.is_public:
            return {'error': 'Заявка не найдена'}, 404

        return {'error': 'Нельзя редактировать чужую заявку'}, 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        data = {}

    error = validate_gift(data)

    if error:
        return {'error': error}, 400

    gift.workshop_id = data['workshop_id']
    gift.name = data['name'].strip()
    gift.quantity = data['quantity']
    gift.is_public = data.get('is_public') is True

    db.session.commit()

    return gift_to_dict(gift), 200


# 6. Удаление заявки
@lab9.route('/lab9/rest-api/gifts/<int:id>', methods=['DELETE'])
def delete_gift(id):
    if not current_user.is_authenticated:
        return {'error': 'Необходимо войти в систему'}, 401

    gift = gift_requests.query.get(id)

    if not gift:
        return {'error': 'Заявка не найдена'}, 404

    if gift.user_id != current_user.id:
        if not gift.is_public:
            return {'error': 'Заявка не найдена'}, 404

        return {'error': 'Нельзя удалять чужую заявку'}, 403

    db.session.delete(gift)
    db.session.commit()

    return '', 204