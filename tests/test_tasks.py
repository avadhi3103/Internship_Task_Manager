import pytest


def create_task(client, headers, **fields):
    payload = {'title': 'Write report', **fields}
    return client.post('/api/tasks/', json=payload, headers=headers)


def test_task_crud(client, alice):
    res = create_task(client, alice, description='first draft', priority='high')
    assert res.status_code == 201
    task = res.get_json()
    assert task['status'] == 'pending'
    assert task['created_at'].endswith('+00:00')

    listed = client.get('/api/tasks/', headers=alice).get_json()
    assert [t['id'] for t in listed] == [task['id']]

    res = client.patch(f"/api/tasks/{task['id']}", headers=alice,
                       json={'status': 'in_progress', 'title': 'Write final report'})
    assert res.status_code == 200
    assert res.get_json()['status'] == 'in_progress'
    assert res.get_json()['title'] == 'Write final report'

    res = client.delete(f"/api/tasks/{task['id']}", headers=alice)
    assert res.status_code == 200
    assert client.get('/api/tasks/', headers=alice).get_json() == []


def test_patch_can_clear_description(client, alice):
    task = create_task(client, alice, description='notes').get_json()
    res = client.patch(f"/api/tasks/{task['id']}", headers=alice, json={'description': ''})
    assert res.status_code == 200
    assert res.get_json()['description'] == ''


def test_patch_without_json_body_is_400(client, alice):
    task = create_task(client, alice).get_json()
    res = client.patch(f"/api/tasks/{task['id']}", headers=alice,
                       data='not json', content_type='text/plain')
    assert res.status_code == 400


def test_patch_rejects_empty_title(client, alice):
    task = create_task(client, alice).get_json()
    res = client.patch(f"/api/tasks/{task['id']}", headers=alice, json={'title': ''})
    assert res.status_code == 400


@pytest.mark.parametrize('field,value', [('priority', 'urgent'), ('status', 'done')])
def test_invalid_priority_or_status_is_400(client, alice, field, value):
    assert create_task(client, alice, **{field: value}).status_code == 400

    task = create_task(client, alice).get_json()
    res = client.patch(f"/api/tasks/{task['id']}", headers=alice, json={field: value})
    assert res.status_code == 400
    unchanged = client.get('/api/tasks/', headers=alice).get_json()[0]
    assert unchanged[field] == task[field]


def test_users_cannot_touch_each_others_tasks(client, alice, bob):
    task = create_task(client, alice, description='private').get_json()
    url = f"/api/tasks/{task['id']}"

    assert client.get('/api/tasks/', headers=bob).get_json() == []
    assert client.patch(url, headers=bob, json={'title': 'hijacked'}).status_code == 404
    assert client.delete(url, headers=bob).status_code == 404

    [still_there] = client.get('/api/tasks/', headers=alice).get_json()
    assert still_there['title'] == 'Write report'
    assert still_there['description'] == 'private'


def test_tasks_require_token(client):
    assert client.get('/api/tasks/').status_code == 401
