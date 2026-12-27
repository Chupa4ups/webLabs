// Отправка запроса к API
function apiRequest(url, options) {
    return fetch(url, options)
        .then(function (response) {
            if (response.status === 204) {
                return null;
            }

            return response.json().then(function (data) {
                if (!response.ok) {
                    throw new Error(data.error || 'Ошибка запроса');
                }

                return data;
            });
        });
}


// Получение списка мастерских
function loadWorkshops() {
    apiRequest('/lab9/rest-api/workshops/')
        .then(function (workshops) {
            let list = document.getElementById('workshop-list');
            let select = document.getElementById('workshop-id');

            list.innerHTML = '';

            if (select) {
                select.innerHTML = '';
            }

            for (let workshop of workshops) {
                let li = document.createElement('li');

                li.textContent = workshop.name;
                list.appendChild(li);

                if (select) {
                    let option = document.createElement('option');

                    option.value = workshop.id;
                    option.textContent = workshop.name;

                    select.appendChild(option);
                }
            }
        })
        .catch(function (error) {
            document.getElementById('page-error').textContent =
                error.message;
        });
}


// Получение и вывод списка заявок
function fillGiftList() {
    apiRequest('/lab9/rest-api/gifts/')
        .then(function (gifts) {
            let tbody = document.getElementById('gift-list');

            tbody.innerHTML = '';

            for (let gift of gifts) {
                let tr = document.createElement('tr');

                let name = document.createElement('td');
                let workshop = document.createElement('td');
                let quantity = document.createElement('td');
                let publicity = document.createElement('td');
                let actions = document.createElement('td');

                name.textContent = gift.name;
                workshop.textContent = gift.workshop_name;
                quantity.textContent = gift.quantity;
                publicity.textContent = gift.is_public
                    ? 'Публичная'
                    : 'Приватная';

                if (gift.is_owner) {
                    let editButton = document.createElement('button');

                    editButton.textContent = 'Редактировать';
                    editButton.onclick = function () {
                        editGift(gift.id);
                    };

                    let deleteButton = document.createElement('button');

                    deleteButton.textContent = 'Удалить';
                    deleteButton.className = 'delete-button';
                    deleteButton.onclick = function () {
                        deleteGift(gift.id, gift.name);
                    };

                    actions.appendChild(editButton);
                    actions.appendChild(deleteButton);
                } else {
                    actions.textContent = '—';
                }

                tr.appendChild(name);
                tr.appendChild(workshop);
                tr.appendChild(quantity);
                tr.appendChild(publicity);
                tr.appendChild(actions);

                tbody.appendChild(tr);
            }

            if (gifts.length === 0) {
                let tr = document.createElement('tr');
                let td = document.createElement('td');

                td.colSpan = 5;
                td.textContent = 'Заявок пока нет';

                tr.appendChild(td);
                tbody.appendChild(tr);
            }
        })
        .catch(function (error) {
            document.getElementById('page-error').textContent =
                error.message;
        });
}


// Открытие модального окна
function showModal() {
    document.getElementById('form-error').textContent = '';
    document.getElementById('gift-modal').hidden = false;
}


// Закрытие модального окна
function hideModal() {
    document.getElementById('gift-modal').hidden = true;
}


// Добавление заявки
function addGift() {
    document.getElementById('modal-title').textContent =
        'Добавление заявки';

    document.getElementById('gift-id').value = '';
    document.getElementById('gift-name').value = '';
    document.getElementById('workshop-id').selectedIndex = 0;
    document.getElementById('gift-quantity').value = 1;
    document.getElementById('gift-public').checked = false;

    showModal();
}


// Редактирование заявки
function editGift(id) {
    document.getElementById('page-error').textContent = '';

    apiRequest('/lab9/rest-api/gifts/' + id)
        .then(function (gift) {
            document.getElementById('modal-title').textContent =
                'Редактирование заявки';

            document.getElementById('gift-id').value = gift.id;
            document.getElementById('gift-name').value = gift.name;
            document.getElementById('workshop-id').value =
                gift.workshop_id;
            document.getElementById('gift-quantity').value =
                gift.quantity;
            document.getElementById('gift-public').checked =
                gift.is_public;

            showModal();
        })
        .catch(function (error) {
            document.getElementById('page-error').textContent =
                error.message;
        });
}


// Создание или сохранение изменений заявки
function sendGift(event) {
    event.preventDefault();

    document.getElementById('form-error').textContent = '';
    document.getElementById('page-error').textContent = '';

    let id = document.getElementById('gift-id').value;

    let gift = {
        name: document.getElementById('gift-name').value,
        workshop_id: Number(
            document.getElementById('workshop-id').value
        ),
        quantity: Number(
            document.getElementById('gift-quantity').value
        ),
        is_public: document.getElementById('gift-public').checked
    };

    let url = '/lab9/rest-api/gifts/';
    let method = 'POST';

    if (id) {
        url += id;
        method = 'PUT';
    }

    apiRequest(url, {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(gift)
    })
        .then(function () {
            hideModal();
            fillGiftList();
        })
        .catch(function (error) {
            document.getElementById('form-error').textContent =
                error.message;
        });
}


// Удаление заявки
function deleteGift(id, name) {
    if (!confirm('Удалить заявку «' + name + '»?')) {
        return;
    }

    document.getElementById('page-error').textContent = '';

    apiRequest('/lab9/rest-api/gifts/' + id, {
        method: 'DELETE'
    })
        .then(function () {
            fillGiftList();
        })
        .catch(function (error) {
            document.getElementById('page-error').textContent =
                error.message;
        });
}


// Загрузка данных при открытии страницы
loadWorkshops();
fillGiftList();