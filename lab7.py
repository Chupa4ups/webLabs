
from flask import Blueprint, render_template, request

lab7 = Blueprint('lab7', __name__)


@lab7.route('/lab7/')
def main():
    return render_template('lab7/lab7.html')


films = [
    {
        'title': 'Interstellar',
        'title_ru': 'Интерстеллар',
        'year': 2014,
        'description': 'Группа исследователей отправляется в космос на поиски новой планеты для человечества.'
    },
    {
        'title': 'The Shawshank Redemption',
        'title_ru': 'Побег из Шоушенка',
        'year': 1994,
        'description': 'Банкир Энди Дюфрейн оказывается в тюрьме за преступление, которого не совершал.'
    },
    {
        'title': 'The Green Mile',
        'title_ru': 'Начало',
        'year': 1999,
        'description': 'Профессиональный вор Доминик Кобб, извлекающий секреты из подсознания спящих людей, получает обратное \
                        задание — внедрить идею в разум наследника крупной корпорации.'
    },
    {
        'title': 'Fight Club',
        'title_ru': 'Бойцовский клуб',
        'year': 1999,
        'description': 'Обычный офисный работник знакомится с Тайлером Дёрденом и создаёт подпольный бойцовский клуб.'
    },
    {
        'title': 'Léon',
        'title_ru': 'Криминальное чтиво',
        'year': 1994,
        'description': 'Несколько переплетающихся историй из жизни лос-анджелесских бандитов, боксера и грабителей закусочной, \
                        рассказанных в нелинейном порядке с фирменными диалогами Квентина Тарантино.'
    }
]


@lab7.route('/lab7/rest-api/films/', methods=['GET'])
def get_films():
    return films


@lab7.route('/lab7/rest-api/films/<int:id>', methods=['GET'])
def get_film(id):
    if id < 0 or id >= len(films):
        return 'Фильм не найден', 404
    return films[id]


@lab7.route('/lab7/rest-api/films/<int:id>', methods=['DELETE'])
def del_film(id):
    if id < 0 or id >= len(films):
        return 'Фильм не найден', 404
    del films[id]
    return '', 204


@lab7.route('/lab7/rest-api/films/<int:id>', methods=['PUT'])
def put_film(id):
    if id < 0 or id >= len(films):
        return 'Фильм не найден', 404

    film = request.get_json()

    if not film['description']:
        return {'description': 'Заполните описание'}, 400

    if not film['title']:
        film['title'] = film['title_ru']

    films[id] = film
    return films[id]


@lab7.route('/lab7/rest-api/films/', methods=['POST'])
def add_film():
    film = request.get_json()

    if not film['description']:
        return {'description': 'Заполните описание'}, 400

    if not film['title']:
        film['title'] = film['title_ru']

    films.append(film)
    return str(len(films) - 1)