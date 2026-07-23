# To run this test file, run python -m pytest Phase1/workapp1.6/tests -q
from models import User
from database import SessionLocal
import bcrypt

def user_creation(username, email, password, client):
    # User creation
    user = client.post("/users", json={'username': username, 'email': email, 'password': password})
    assert user.status_code == 200
    response = client.post('/login', data={'username': username, 'password': password})
    assert response.status_code == 200
    body = response.json()
    assert body['token_type'] == 'bearer'
    assert 'access_token' in body
    token = body['access_token']
    auth_header = {
        'Authorization': "Bearer " + token
    }

    return user, auth_header

def workout_creation():

    # User creating workout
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

    return workout_data

def log_workout_and_retrieve_id(workout, auth_header, client):
    response = client.post('/workouts', json=workout, headers=auth_header)
    assert response.status_code == 200
    response_body = response.json()
    workout_id = response_body['id']
    return workout_id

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

    # User 1 creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

    # Workout1 creation
    workout1 = workout_creation()

    # Workout existence verification
    output = client.post('/workouts', json=workout1, headers=auth_header1)
    assert output.status_code == 200
    output_body = output.json()
    assert output_body['workout_type'] == 'Push'
    assert output_body['exercises'][0]['exercise_name'] == 'Bench Press'
    assert output_body['exercises'][0]['sets'][0]['weight'] == 225 # Need the key for the dictionaries and then the numbers for the lists inside the dictionaries

def test_user_cannot_view_other_user_workout(client):
    
    # User 1 creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

    # Workout1 creation
    workout1 = workout_creation()

    output = client.post('/workouts', json=workout1, headers=auth_header1)
    assert output.status_code == 200
    output_json = output.json()
    workout_id = output_json['id']

    # User 2 creation
    _, auth_header2 = user_creation('user2', 'email2', 'pass2', client)

    # User 2 trying to access user 1's workout
    failed_output = client.get(f'/workouts/{workout_id}', headers=auth_header2)
    assert failed_output.status_code == 404

def test_duplicate_exercise_positions_are_rejected(client):
    
    # User creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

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

    output = client.post('/workouts', json=workout_data, headers=auth_header1)
    assert output.status_code == 409

def test_duplicate_set_numbers_are_rejected(client):

    # User creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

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

    output = client.post('/workouts', json=workout_data, headers=auth_header1)
    assert output.status_code == 409

def test_empty_list_view_workouts(client):

    # User creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)
    response = client.get('/workouts', headers=auth_header1)
    assert response.status_code == 200
    assert response.json() == []

def test_bcrypt_hash_is_upgraded_to_argon2_after_login(client):
    try:
        # Creating the user with the old bcrypt password hashing

        db = SessionLocal()

        legacypassword = 'legacypassword'.encode() # Need to encode before passing to bcrypt because it expects bytes
        legacy_password = bcrypt.hashpw(legacypassword, bcrypt.gensalt())

        legacy_user = User(
            username='legacyuser',
            email='legacyemail',
            hashed_password=legacy_password.decode('utf-8') # Decode back to string to be saved to table
        )

        db.add(legacy_user)
        db.commit()

        assert legacy_user.hashed_password.startswith("$2") # Check if it is bcrypt

        response = client.post('/login', data={'username': 'legacyuser', 'password': 'legacypassword'})
        assert response.status_code == 200

        db.refresh(legacy_user) # Refresh because it should be updated from bcrypt to argon2 upon calling the login endpoint

        assert legacy_user.hashed_password.startswith("$argon2") # Check if it was updated to argon properly.
    finally:
        db.close()

def test_invalid_rpe_is_rejected(client):

    # User creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

    # User creating a workout with invalid rpe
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
                'set_number': 2, 
                'reps': 7,
                'weight': 225,
                'rpe': 15.0 # Invalid rpe value
            }]
        }]
    }

    output = client.post('/workouts', json=workout_data, headers=auth_header1)
    assert output.status_code == 422

def test_user_can_update_own_workout(client):

    # User 1 creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

    # Workout1 creation
    workout1 = workout_creation()

    # Workout existence verification
    workout_id = log_workout_and_retrieve_id(workout1, auth_header1, client)

    # Attempting to update workout
    updated_data = {
        'workout_type': 'Pull'
    }
    # Pass just the new updated value. Rest of the data should stay unchanged
    update = client.put(f'/workouts/{workout_id}', json=updated_data, headers=auth_header1)
    assert update.status_code == 200
    update_body = update.json()

    # Checking if just workout_type changed and notes remained what they were previously.
    assert update_body['workout_type'] == 'Pull'
    assert update_body['notes'] == 'Good lift'

def test_user_can_delete_own_workout(client):

    # User 1 creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

    # Workout1 creation
    workout1 = workout_creation()

    # Workout existence verification
    workout_id = log_workout_and_retrieve_id(workout1, auth_header1, client)

    # Attempt to delete workout
    output = client.delete(f'/workouts/{workout_id}', headers=auth_header1)
    assert output.status_code == 200

    # Checking if its actually deleted
    check = client.get(f'/workouts/{workout_id}', headers=auth_header1)
    assert check.status_code == 404

def test_user_cannot_update_other_user_workout(client):

    # User 1 creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

    # Workout1 creation
    workout1 = workout_creation()

    # User 2 creation
    _, auth_header2 = user_creation('user2', 'email2', 'pass2', client)

    workout_id = log_workout_and_retrieve_id(workout1, auth_header1, client)

    update_body = {
        'workout_type': 'Pull'
    }
    update = client.put(f'/workouts/{workout_id}', json=update_body, headers=auth_header2)
    assert update.status_code == 404

def test_user_cannot_delete_other_user_workout(client):

    # User 1 creation
    _, auth_header1 = user_creation('user1', 'email1', 'pass1', client)

    # Workout1 creation
    workout1 = workout_creation()

    # User 2 creation
    _, auth_header2 = user_creation('user2', 'email2', 'pass2', client)

    workout_id = log_workout_and_retrieve_id(workout1, auth_header1, client)
    
    delete = client.delete(f'/workouts/{workout_id}', headers=auth_header2)
    assert delete.status_code == 404

    check = client.get(f'/workouts/{workout_id}', headers=auth_header1)
    assert check.status_code == 200