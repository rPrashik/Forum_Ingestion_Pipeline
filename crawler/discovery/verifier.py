import requests
from bs4 import BeautifulSoup


class ProfileVerifier:

    def __init__(self, session: requests.Session):
        self.session = session


    def verify_profile(self, profile_url: str) -> bool:
        """
        Verify whether a profile URL belongs to an existing user.
        """

        try:
            response = self.session.get(
                profile_url,
                timeout=15
            )

            # HTTP check
            if response.status_code != 200:
                return False


            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )


            # MyBB profile indicator
            profile_info = soup.find(
                "span",
                class_="profile__info-type",
                string=lambda x: x and "Joined" in x
            )


            if profile_info:
                return True


            return False


        except requests.RequestException:
            return False