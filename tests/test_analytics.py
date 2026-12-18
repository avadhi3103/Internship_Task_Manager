def test_analytics_empty(client, alice):
    res = client.get('/api/analytics/', headers=alice)
    assert res.status_code == 200
    body = res.get_json()
    assert body['total'] == 0
    assert body['completion_percentage'] == 0.0


def test_analytics_counts_only_own_tasks(client, alice, bob):
    specs = [('pending', 'low'), ('pending', 'high'), ('in_progress', 'high'),
             ('completed', 'medium')]
    for status, priority in specs:
        client.post('/api/tasks/', headers=alice,
                    json={'title': 't', 'status': status, 'priority': priority})
    client.post('/api/tasks/', headers=bob, json={'title': 'bob task', 'status': 'completed'})

    body = client.get('/api/analytics/', headers=alice).get_json()
    assert body['total'] == 4
    assert body['pending'] == 2
    assert body['in_progress'] == 1
    assert body['completed'] == 1
    assert body['completion_percentage'] == 25.0
    assert body['priority_breakdown'] == {'high': 2, 'low': 1, 'medium': 1}
