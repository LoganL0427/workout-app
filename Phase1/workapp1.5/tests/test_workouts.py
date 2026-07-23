# To run this test file, run python -m pytest Phase1/workapp1.5/tests -q

def test_user_can_register(client): # Function must begin with test_ to be an actual pytest test function

    # User creation
    response = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert response.status_code == 200
    body = response.json() # Parses response into a python dictionary
    assert body['username'] == 'testuser'
    assert body['email'] == 'testemail'
    assert 'id' in body # Checking if username and email are correct, and id was created properly.

def test_user_can_login(client):

    # User creation
    user = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert user.status_code == 200

    # User trying to login to their account
    response = client.post('/login', data={'username': 'testuser', 'password': 'testpassword'})
    assert response.status_code == 200
    body = response.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body

def test_duplicate_user_is_rejected(client):
    
    # User 1 creation
    user = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert user.status_code == 200

    # User 2 trying to create user with User 1's identification values
    response = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert response.status_code == 409

def test_authenticated_user_can_create_workout(client):

    # User creation
    user = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert user.status_code == 200
    response = client.post('/login', data={'username': 'testuser', 'password': 'testpassword'})
    assert response.status_code == 200
    body = response.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body
    token = body['access_token']
    auth_header = {
        'Authorization': "Bearer " + token
    }

    # Workout creation
    workout_data = {
        'workout_type': 'Push',
        'notes': 'Good lift',
        'exercises': [{
            'exercise_name': 'Bench Press',
            'position': 1,
            'sets': [{
                'set_number': 1,
                'reps': 8,
                'weight': 225,
                'rpe': 6.5
            }]
        }]
    }

    # Workout existence verification
    output = client.post('/workouts', json=workout_data, headers=auth_header)
    assert output.status_code == 200
    output_body = output.json()
    assert output_body['workout_type'] == 'Push'
    assert output_body['exercises'][0]['exercise_name'] == 'Bench Press'
    assert output_body['exercises'][0]['sets'][0]['weight'] == 225 # Need the key for the dictionaries and then the numbers for the lists inside the dictionaries

def test_user_cannot_view_other_user_workout(client):
    
    # User 1 creation
    user = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert user.status_code == 200
    response = client.post('/login', data={'username': 'testuser', 'password': 'testpassword'})
    assert response.status_code == 200
    body = response.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body
    token = body['access_token']
    auth_header = {
        'Authorization': "Bearer " + token
    }

    # User 1 creating workout
    workout_data = {
        'workout_type': 'Push',
        'notes': 'Good lift',
        'exercises': [{
            'exercise_name': 'Bench Press',
            'position': 1,
            'sets': [{
                'set_number': 1,
                'reps': 8,
                'weight': 225,
                'rpe': 6.5
            }]
        }]
    }
    output = client.post('/workouts', json=workout_data, headers=auth_header)
    assert output.status_code == 200
    output_json = output.json()
    workout_id = output_json['id']

    # User 2 creation
    user2 = client.post("/users", json={'username': 'testuser2', 'email': 'testemail2', 'password': 'testpassword2'})
    assert user2.status_code == 200
    response2 = client.post('/login', data={'username': 'testuser2', 'password': 'testpassword2'})
    assert response2.status_code == 200
    body2 = response2.json()
    assert body2['token_type'] == 'bearer'
    assert 'access_token' in body2
    token = body2['access_token']
    auth_header2 = {
        'Authorization': "Bearer " + token
    }

    # User 2 trying to access user 1's workout
    failed_output = client.get(f'/workouts/{workout_id}', headers=auth_header2)
    assert failed_output.status_code == 404

def test_duplicate_exercise_positions_are_rejected(client):
    
    # User creation
    user = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert user.status_code == 200
    response = client.post('/login', data={'username': 'testuser', 'password': 'testpassword'})
    assert response.status_code == 200
    body = response.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body
    token = body['access_token']
    auth_header = {
        'Authorization': "Bearer " + token
    }

    # User creating a workout with duplicate positions
    workout_data = {
        'workout_type': 'Push',
        'notes': 'Good lift',
        'exercises': [{
            'exercise_name': 'Bench Press',
            'position': 1,
            'sets': [{
                'set_number': 1,
                'reps': 8,
                'weight': 225,
                'rpe': 6.5
            }]
        },
        {'exercise_name': 'Shoulder Press',
            'position': 1, # Position set to 1 again (duplicate)
            'sets': [{
                'set_number': 1,
                'reps': 6,
                'weight': 185,
                'rpe': 8.0
            }]
        }]
    }

    output = client.post('/workouts', json=workout_data, headers=auth_header)
    assert output.status_code == 409

def test_duplicate_set_numbers_are_rejected(client):

    # User creation
    user = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert user.status_code == 200
    response = client.post('/login', data={'username': 'testuser', 'password': 'testpassword'})
    assert response.status_code == 200
    body = response.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body
    token = body['access_token']
    auth_header = {
        'Authorization': "Bearer " + token
    }

    # User creating a workout with duplicate set numbers
    workout_data = {
        'workout_type': 'Push',
        'notes': 'Good lift',
        'exercises': [{
            'exercise_name': 'Bench Press',
            'position': 1,
            'sets': [{
                'set_number': 1,
                'reps': 8,
                'weight': 225,
                'rpe': 6.5
            },
            {
                'set_number': 1, # Set number set to 1 again (duplicate)
                'reps': 7,
                'weight': 225,
                'rpe': 7.6
            }]
        }]
    }

    output = client.post('/workouts', json=workout_data, headers=auth_header)
    assert output.status_code == 409

def test_empty_list_view_workouts(client):

    # User creation
    user = client.post("/users", json={'username': 'testuser', 'email': 'testemail', 'password': 'testpassword'})
    assert user.status_code == 200
    response = client.post('/login', data={'username': 'testuser', 'password': 'testpassword'})
    assert response.status_code == 200
    body = response.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body
    token = body['access_token']
    auth_header = {
        'Authorization': "Bearer " + token
    }
    response = client.get('/workouts', headers=auth_header)
    assert response.status_code == 200
    assert response.json() == []