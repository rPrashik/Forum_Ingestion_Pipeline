### Download a webpage successfully, and turns its raw code into a searchable format so you can easily extract [parse data] using parser

from bs4 import BeautifulSoup

## Function to fetch the profile page of a user

def fetch_profile(session, profile_url):

    response = session.get(profile_url)

    if response.status_code != 200:
        raise Exception(
            f"HTTP {response.status_code}"
        )

    soup = BeautifulSoup(response.text, "html.parser")

    # Validation
    username = soup.select_one(
        ".profile__user-basic-info .profile__username"
    )

    if username is None:
        print(f"Failed to parse profile: {profile_url}")
        return None

    return soup
