from test_workouts import user_creation

def test_user_can_view_profile_information(client):
    _, auth_header1 = user_creation(client)

    response = client.get('/profile', headers=auth_header1)
    assert response.status_code == 200

    body = response.json()
    assert body['username'] == 'username1'
    assert body['email'] == 'email1'

def test_user_can_change_profile_password(client):
    _, auth_header1 = user_creation(client)

    new_password = {
        'current_password': 'password1',
        'new_password': 'password2'
    }

    response1 = client.patch('/profile/password', json=new_password, headers=auth_header1)
    assert response1.status_code == 200

    response2 = client.post('/login', data={'username': 'username1', 'password': 'password2'})
    assert response2.status_code == 200
    body = response2.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body

def test_user_can_change_profile_email(client):
    _, auth_header1 = user_creation(client)

    new_email = {
        'email': 'test@testing.com'
    }

    response = client.patch('/profile/email', json=new_email, headers=auth_header1)
    assert response.status_code == 200
    body = response.json()
    assert body['email'] == 'test@testing.com'