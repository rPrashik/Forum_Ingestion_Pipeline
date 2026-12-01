import requests
from bs4 import BeautifulSoup

from configs.settings import LOGIN_URL, BASE_URL, USERNAME, PASSWORD

def login():

    if not USERNAME or not PASSWORD:
        raise RuntimeError("Set FORUM_USERNAME and FORUM_PASSWORD before running the pipeline.")

    session = requests.Session()

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 Chrome/138.0 Safari/537.36"
        )
    }

    login_page = session.get(
        LOGIN_URL,
        headers=headers
    )

    print(login_page.status_code)
    print(login_page.url)

    if login_page.status_code != 200:
        raise Exception("Unable to open login page.")

    soup = BeautifulSoup(login_page.text, "html.parser")

    token = soup.find("input", {"name": "my_post_key"})

    if token is None:
        raise Exception("Unable to find my_post_key.")

    my_post_key = token["value"]

    payload = {
        "username": USERNAME,
        "password": PASSWORD,
        "my_post_key": my_post_key,
        "action": "do_login",
        "submit": "Login",
        "url": f"{BASE_URL}/index.php"
    }

    session.post(
        LOGIN_URL,
        data=payload,
        headers=headers,
        allow_redirects=True
    )

    session.get(BASE_URL, headers=headers)

    cookies = session.cookies.get_dict()

    if "RF_mybbuser" in cookies:
        print(" Login Successful")
    else:
        raise RuntimeError("Forum login failed.")

    return session
