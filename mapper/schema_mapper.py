from uuid import uuid5, NAMESPACE_URL
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def map_to_schema(parsed_profile):
    """
    Convert parsed profile data into the standard Elasticsearch schema.
    """

    profile_url = parsed_profile["profile_url"]

    profile_uuid = str(uuid5(NAMESPACE_URL, profile_url))

    document = {

        # Core
        "uuid": profile_uuid,
        "platform_name": "raidforums",
        "username": parsed_profile.get("username"),
        "profile_url": profile_url,

        # User ID
        "platform_user_id": {
            "id": parsed_profile["platform_user_id"]["id"],
            "platform_user_url": parsed_profile["platform_user_id"]["platform_user_url"]
        },

        # Basic Information
        "role_rank": parsed_profile.get("role_rank"),
        "location": None,
        "tags": [],

        "registration_date": parsed_profile.get("registration_date"),
        "last_visit": parsed_profile.get("last_visit"),

        # Statistics
        "total_posts": parsed_profile.get("total_posts", 0),
        "total_threads": parsed_profile.get("total_threads", 0),

        "time_online": parsed_profile.get("time_spent_online"),

        "scraped_at": datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).isoformat(),

        "forum_reputation_score": parsed_profile.get(
            "forum_reputation_score",
            0
        ),

        "reaction_score": parsed_profile.get("reaction_score", 0),

        # Profile
        "awards": parsed_profile.get("awards", []),
        "avatar_image": parsed_profile.get("avatar_image"),

        # Referrals
        "members_referred": parsed_profile.get("members_referred", []),

        # Username History
        "username_history": parsed_profile.get("username_history", []),

        # Contact Information
        "contact_information": {},

        # Metadata
        "metadata": {
            "reputation_details":
                parsed_profile.get("reputation_details", {}),

            "activity_metrics": {
                "threads_per_day": parsed_profile.get("threads_per_day"),
                "percent_of_total_threads": parsed_profile.get("percent_of_total_threads"),
                "posts_per_day": parsed_profile.get("posts_per_day"),
                "percent_of_total_posts": parsed_profile.get("percent_of_total_posts"),
                "user_threads_url": parsed_profile.get("user_threads_url"),
                "user_posts_url": parsed_profile.get("user_posts_url")
            },
            "raw_fields": {

                "status": parsed_profile.get("status"),
                "last_visit_relative": parsed_profile.get(
                    "last_visit_relative"
                ),
                "username_changes": parsed_profile.get(
                    "username_changes"
                )
            }
        }
    }

    return document
