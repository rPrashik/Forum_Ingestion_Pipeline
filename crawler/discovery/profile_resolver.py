import re


class ProfileResolver:

    def __init__(
        self,
        session,
        own_uid=None
    ):
        self.session = session
        self.own_uid = own_uid



    def resolve_uid(
        self,
        profile_url
    ):

        try:

            print(
                f"Resolving: {profile_url}"
            )


            response = self.session.get(
                profile_url,
                timeout=15
            )


            if response.status_code != 200:

                print(
                    "Failed page"
                )

                return None



            # Extract username from URL
            username = None

            if "/User-" in profile_url:

                username = (
                    profile_url
                    .split("/User-")[-1]
                    .lower()
                )



            # Find all UID references
            matches = re.findall(
                r"member\?action=profile&uid=(\d+)",
                response.text
            )


            if not matches:

                print(
                    "UID not found"
                )

                return None



            # Remove duplicates
            unique_uids = list(
                set(
                    int(uid)
                    for uid in matches
                )
            )


            for uid in unique_uids:


                # Ignore logged-in user UID

                if self.own_uid and uid == self.own_uid:

                    continue



                # Check if this UID belongs to target username
                pattern = (
                    rf"User-{re.escape(username)}"
                    rf".*?"
                    rf"uid={uid}"
                )


                if re.search(
                    pattern,
                    response.text,
                    re.IGNORECASE | re.DOTALL
                ):

                    print(
                        f"UID Found: {uid}"
                    )

                    return uid



            # fallback:
            # return first UID which is not own UID

            for uid in unique_uids:

                if uid != self.own_uid:

                    print(
                        f"UID Found (fallback): {uid}"
                    )

                    return uid



            print(
                "Valid UID not found"
            )

            return None



        except Exception as e:

            print(
                f"Resolver error: {e}"
            )

            return None