# To run this test file, run python -m pytest Phase1/workapp1.13/tests/test_body_metrics.py -q

from test_workouts import user_creation

def body_metric_creation():

    body_metrics = {
        'height': 72,
        'weight': 200,
        'waist': 32,
        'chest': 42,
        'shoulders': 50,
        'hips': 40,
        'left_arm': 16,
        'right_arm': 16.5,
        'left_thigh': 25,
        'right_thigh': 25.5,
        'left_calf': 16,
        'right_calf': 16,
        'neck': 15.5
    }

    return body_metrics

def users_and_body_metric_creation(client):

    _, auth_header1 = user_creation(client)

    body_metrics = body_metric_creation()

    _, auth_header2 = user_creation(client, 'user2', 'email2', 'pass2')

    return auth_header1, body_metrics, auth_header2

def log_and_retrieve_body_metrics_id(body_metrics, auth_header, client):
    response = client.post('/body-metrics', json=body_metrics, headers=auth_header)
    assert response.status_code == 200

    response_body = response.json()
    body_metric_id = response_body['id']
    return body_metric_id

def test_user_can_add_own_body_metrics(client):
    
    auth_header1, body_metrics, _ = users_and_body_metric_creation(client)
    
    output = client.post('/body-metrics', json=body_metrics, headers=auth_header1)

    assert output.status_code == 200

    output_body = output.json()

    assert output_body['weight'] == 200
    assert output_body['height'] == 72
    assert output_body['waist'] == 32
    assert output_body['chest'] == 42
    assert output_body['shoulders'] == 50
    assert output_body['hips'] == 40
    assert output_body['left_arm'] == 16
    assert output_body['right_arm'] == 16.5
    assert output_body['left_thigh'] == 25
    assert output_body['right_thigh'] == 25.5
    assert output_body['left_calf'] == 16
    assert output_body['right_calf'] == 16
    assert output_body['neck'] == 15.5

def test_user_can_view_own_body_metrics(client):
    auth_header1, body_metrics, _ = users_and_body_metric_creation(client)
    log_and_retrieve_body_metrics_id(body_metrics, auth_header1, client)
    output = client.get('/body-metrics', headers=auth_header1)

    assert output.status_code == 200

    output_body = output.json()

    assert output_body[0]['height'] == 72
    assert output_body[0]['weight'] == 200
    assert output_body[0]['waist'] == 32
    assert output_body[0]['chest'] == 42
    assert output_body[0]['shoulders'] == 50
    assert output_body[0]['hips'] == 40
    assert output_body[0]['left_arm'] == 16
    assert output_body[0]['right_arm'] == 16.5
    assert output_body[0]['left_thigh'] == 25
    assert output_body[0]['right_thigh'] == 25.5
    assert output_body[0]['left_calf'] == 16
    assert output_body[0]['right_calf'] == 16
    assert output_body[0]['neck'] == 15.5

def test_user_cannot_view_other_user_body_metrics(client):

    auth_header1, body_metrics, auth_header2 = users_and_body_metric_creation(client)
    
    output1 = client.post('/body-metrics', json=body_metrics, headers=auth_header1)

    assert output1.status_code == 200

    output2 = client.get('/body-metrics', headers=auth_header2)

    assert output2.status_code == 200
    
    output2_body = output2.json()
    assert output2_body == []

def test_user_can_view_own_single_body_metric(client):
    auth_header1, body_metrics, _ = users_and_body_metric_creation(client)
    
    body_metric_id = log_and_retrieve_body_metrics_id(body_metrics, auth_header1, client)
    output = client.get(f'/body-metrics/{body_metric_id}', headers=auth_header1)
    assert output.status_code == 200
    output_body = output.json()
    assert output_body['height'] == 72
    assert output_body['weight'] == 200
    assert output_body['waist'] == 32
    assert output_body['chest'] == 42
    assert output_body['shoulders'] == 50
    assert output_body['hips'] == 40
    assert output_body['left_arm'] == 16
    assert output_body['right_arm'] == 16.5
    assert output_body['left_thigh'] == 25
    assert output_body['right_thigh'] == 25.5
    assert output_body['left_calf'] == 16
    assert output_body['right_calf'] == 16
    assert output_body['neck'] == 15.5
    

def test_user_cannot_view_other_user_single_body_metrics(client):
    auth_header1, body_metrics, auth_header2 = users_and_body_metric_creation(client)
    
    body_metric_id = log_and_retrieve_body_metrics_id(body_metrics, auth_header1, client)
    output = client.get(f'/body-metrics/{body_metric_id}', headers=auth_header2)
    assert output.status_code == 404

def test_user_can_edit_own_body_metrics(client):
    auth_header1, body_metrics, _ = users_and_body_metric_creation(client)
    
    body_metric_id = log_and_retrieve_body_metrics_id(body_metrics, auth_header1, client)

    updated_body_metrics = {
        'weight': 205
    }

    output = client.patch(f'/body-metrics/{body_metric_id}', json=updated_body_metrics, headers=auth_header1)
    assert output.status_code == 200
    output_body = output.json()
    assert output_body['height'] == 72
    assert output_body['weight'] == 205
    assert output_body['waist'] == 32
    assert output_body['chest'] == 42
    assert output_body['shoulders'] == 50
    assert output_body['hips'] == 40
    assert output_body['left_arm'] == 16
    assert output_body['right_arm'] == 16.5
    assert output_body['left_thigh'] == 25
    assert output_body['right_thigh'] == 25.5
    assert output_body['left_calf'] == 16
    assert output_body['right_calf'] == 16
    assert output_body['neck'] == 15.5

def test_user_cannot_edit_other_user_body_metrics(client):
    auth_header1, body_metrics, auth_header2 = users_and_body_metric_creation(client)
    
    body_metric_id = log_and_retrieve_body_metrics_id(body_metrics, auth_header1, client)

    updated_body_metrics = {
        'weight': 205
    }

    output = client.patch(f'/body-metrics/{body_metric_id}', json=updated_body_metrics, headers=auth_header2)
    assert output.status_code == 404

def test_user_can_delete_own_body_metrics(client):
    auth_header1, body_metrics, _ = users_and_body_metric_creation(client)
    
    body_metric_id = log_and_retrieve_body_metrics_id(body_metrics, auth_header1, client)

    output = client.delete(f'/body-metrics/{body_metric_id}', headers=auth_header1)
    assert output.status_code == 200

    deleted_data = client.get(f'/body-metrics/{body_metric_id}', headers=auth_header1)
    assert deleted_data.status_code == 404

def test_user_cannot_delete_other_user_body_metrics(client):
    auth_header1, body_metrics, auth_header2 = users_and_body_metric_creation(client)
    
    body_metric_id = log_and_retrieve_body_metrics_id(body_metrics, auth_header1, client)

    output = client.delete(f'/body-metrics/{body_metric_id}', headers=auth_header2)
    assert output.status_code == 404

    deleted_data = client.get(f'/body-metrics/{body_metric_id}', headers=auth_header1)
    assert deleted_data.status_code == 200

def test_user_cannot_send_empty_body_metrics(client):
    _, auth_header1 = user_creation(client)

    body_metrics = {}

    output = client.post('/body-metrics', json=body_metrics, headers=auth_header1)
    assert output.status_code == 422

def test_user_cannot_send_negative_values(client):
    _, auth_header1 = user_creation(client)

    body_metrics = {
        'date': '2026-07-28',
        'weight': 205,
        'height': -8,
        'waist': 32,
        'chest': 42,
        'shoulders': 50,
        'hips': 40,
        'left_arm': 16,
        'right_arm': 16.5,
        'left_thigh': 25,
        'right_thigh': 25.5,
        'left_calf': 16,
        'right_calf': 16,
        'neck': 15.5
    }

    output = client.post('/body-metrics', json=body_metrics, headers=auth_header1)
    assert output.status_code == 422