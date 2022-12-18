import requests
import json

token = ''
env = {}
with open('local.env', 'r') as r_file:
    for line in r_file:
        if (line.strip() and not ('#' in line)):
            env[line.strip().split('=')[0]] = line.strip().split('=')[1]


def auth_django():
    print('auth_django')
    global token
    url = 'http://localhost:8000/api/auth/login/'

    headersList = {
        'Accept': '*/*',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36',
        'Content-Type': 'application/json'
    }

    payload = json.dumps(
        {
            # 'username': '',
            'email': env['userEmail'],
            'password': env['userPassword']
        }
    )

    response = requests.request('POST', url, data=payload,  headers=headersList)
    print(response.text)
    token = json.loads(response.text)['key']

def auth_google():
    print('auth_google')
    global token
    url = 'http://localhost:8000/api/auth/google/'
    google_client_id = '905930693098-tvji5i03ner41c3fje05i18hpvm3l6mg.apps.googleusercontent.com'
    callback_url = 'localhost:8000/api/auth/google/callback/'
    url = 'https://accounts.google.com/o/oauth2/auth?client_id=905930693098-tvji5i03ner41c3fje05i18hpvm3l6mg.apps.googleusercontent.com&redirect_uri=http%3A%2F%2Flocalhost%3A8000%2Fen%2Faccounts%2Fgoogle%2Flogin%2Fcallback%2F&scope=profile+email&response_type=code&state=XdF9bvAQlcBn'
    url = f'https://accounts.google.com/o/oauth2/v2/?client_id={google_client_id}&redirect_uri={callback_url}&prompt=consent&response_type=token&scope=openid email profile&access_type=offline'
    url = f'https://accounts.google.com/o/oauth2/auth?client_id={google_client_id}&protocol=oauth2&response_type=token&access_type&redirect_uri={callback_url}&scope=openid profile email'

    headersList = {
        'Accept': '*/*',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36',
        'Content-Type': 'application/json'
    }

    response = requests.request('POST', url,  headers=headersList)
    with open('google.html', 'wb') as w_file:
        w_file.write(response.text.encode('utf-8', errors='ignore'))
    print(response.status_code)
    # token = json.loads(response.text)['key']

def get_users():
    # python .\manage.py drf_create_token Admin                     
    # curl --user admin@gmail.com:admin -X GET http://localhost:8000/api/users/
    # curl -X GET http://localhost:8000/api/users/ -H 'Authorization: Token 58bbd8fe612fed88a395c97323b1be1085dee533'
    # curl -X POST http://localhost:8000/api/token/verify/ -H 'Authorization: Token 58bbd8fe612fed88a395c97323b1be1085dee533'

    print('get_users')
    url = 'http://localhost:8000/api/users/'

    headers = {
        'Authorization': f'Token {token}'
    }

    print(headers)
    response = requests.get(url, headers=headers)
    print(response.text)

def get_groups():
    print('get_groups')
    url = 'http://localhost:8000/api/groups/'

    headers = {
        # 'Authorization': f'Token {token}'
    }

   
    response = requests.request('GET', url, headers=headers)
    print(response.text)


def main():
    auth_django()
    # auth_google()


    get_users()
    # get_groups()

if (__name__ == '__main__'):
    main()
