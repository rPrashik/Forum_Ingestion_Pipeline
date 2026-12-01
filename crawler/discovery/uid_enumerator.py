import time
import signal
import json
import os

from crawler.discovery.verifier import ProfileVerifier
from crawler.discovery.producer import DiscoveryProducer
from storage.discovery_storage import DiscoveryStorage


CHECKPOINT_FILE = "crawler/discovery/checkpoint.json"


class UIDEnumerator:

    def __init__(
        self,
        session,
        platform="raidforums",
        base_url="https://raidforums.as",
        start_uid=1,
        end_uid=100
    ):

        self.current_uid = None

        self.session = session
        self.platform = platform
        self.base_url = base_url.rstrip("/")

        self.start_uid = start_uid
        self.end_uid = end_uid

        self.verifier = ProfileVerifier(session)
        self.producer = DiscoveryProducer()
        self.discovery_storage = DiscoveryStorage()


        # Handle CTRL+C safely
        signal.signal(
            signal.SIGINT,
            self.handle_interrupt
        )


    def load_checkpoint(self):

        if not os.path.exists(CHECKPOINT_FILE):
            return self.start_uid


        try:

            with open(
                CHECKPOINT_FILE,
                "r"
            ) as f:

                data = json.load(f)


            return data.get(
                "last_uid",
                self.start_uid
            )


        except (
            FileNotFoundError,
            json.JSONDecodeError
        ):

            return self.start_uid



    def save_checkpoint(
        self,
        uid,
        status="running"
    ):

        with open(
            CHECKPOINT_FILE,
            "w"
        ) as f:

            json.dump(
                {
                    "last_uid": uid,
                    "status": status
                },
                f,
                indent=4
            )



    def generate_profile_url(
        self,
        uid
    ):

        return (
            f"{self.base_url}"
            f"/member?action=profile&uid={uid}"
        )



    def enumerate(self):

        total_checked = 0
        valid_profiles = 0


        start_uid = self.load_checkpoint()


        print(
            f"Starting UID enumeration from {start_uid}"
        )


        try:

            for uid in range(
                start_uid,
                self.end_uid + 1
            ):


                self.current_uid = uid


                total_checked += 1


                profile_url = self.generate_profile_url(
                    uid
                )


                print(
                    f"Checking UID {uid}"
                )


                exists = self.verifier.verify_profile(
                    profile_url
                )


                if exists:

                    valid_profiles += 1


                    if self.discovery_storage.uid_exists(uid):

                        print(
                            f"↻ UID {uid} already discovered, skipping"
                        )


                    else:

                        print(
                            f"✓ New UID {uid}"
                        )


                        self.discovery_storage.save_uid(
                            platform=self.platform,
                            uid=uid
                        )


                        self.producer.publish_uid(
                            platform=self.platform,
                            uid=uid
                        )


                        print(
                            f"[✓] Published UID {uid}"
                        )


                else:

                    print(
                        f"✗ Invalid UID {uid}"
                    )


                # Save progress after every UID
                self.save_checkpoint(
                    uid,
                    status="running"
                )


                time.sleep(0.5)



        except Exception as e:


            print(
                f"Error occurred at UID {self.current_uid}: {e}"
            )


            self.save_checkpoint(
                self.current_uid,
                status="error"
            )


            raise



        finally:


            self.producer.close()


            print(
                "\n========== Discovery Summary =========="
            )

            print(
                f"Checked : {total_checked}"
            )

            print(
                f"Found   : {valid_profiles}"
            )

            print(
                "======================================"
            )



    def handle_interrupt(
        self,
        sig,
        frame
    ):


        print(
            "\nStopping safely..."
        )


        if self.current_uid is not None:


            self.save_checkpoint(
                self.current_uid,
                status="interrupted"
            )


            print(
                f"Saved UID checkpoint: {self.current_uid}"
            )


        self.producer.close()


        exit(0)