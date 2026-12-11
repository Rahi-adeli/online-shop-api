import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db
User = get_user_model()

def test_register_create_member ():
    client = APIClient()

    response = client.post('/api/v1/auth/register/', {
        'username':'reader7',
        'email':'reader7@example.com',
        'phone': '+49163456789',
        'password':'Strong-pass-123',

    },format='json')
    assert response.status_code == 201
    assert 'password' not in response.data
    assert User.objects.filter(username='reader7').exists()



def test_login_and_me():
    User.objects.create_user(

        username = 'reader7',
        email = 'reader7@example.com',
        phone = '+49163456789',
        password ='Strong-pass-123',
    )

    client = APIClient()

    login = client.post('/api/v1/auth/login/', {
        'username':'reader7',
        'password':'Strong-pass-123',
    }, format = 'json'
    )
    assert login.status_code == 200

    client.credentials(HTTP_AUTHORIZATION=F"Bearer {login.data['access']}")

    me = client.get('/api/v1/auth/me/')
    assert me.status_code == 200
    assert me.data['username'] == 'reader7'

    
def test_without_token():
    client = APIClient()
    me = client.get ('/api/v1/auth/me/')
    assert me.status_code == 401



def test_weak_password():
    client = APIClient()
    response = client.post('/api/v1/auth/register/', {
        'username':'reader0',
        'email':'reader0@example.com',
        'phone': '+49163456780',
        'password':'123456',    
        },format= 'json')

    assert response.status_code == 400