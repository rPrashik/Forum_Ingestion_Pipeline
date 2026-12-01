from configs.settings import INDEX_NAME


def create_index(es):
    """
    Create the Elasticsearch index if it does not exist.
    """

    if es.indices.exists(index=INDEX_NAME):                     # it helps to check if the index already exists in Elasticsearch which prevents the code from trying to create an index that already exists, which would result in an error.
        print(f"✅ Index '{INDEX_NAME}' already exists.")
        return

    mapping = {
        "mappings": {
            "properties": {

                "uuid": {
                    "type": "keyword"
                },

                "platform_name": {
                    "type": "keyword"
                },

                "username": {
                    "type": "text"
                },

                "profile_url": {
                    "type": "keyword"
                },

                "platform_user_id": {
                    "properties": {
                        "id": {
                            "type": "long"
                        },
                        "platform_user_url": {
                            "type": "keyword"
                        }
                    }
                },

                "role_rank": {
                    "type": "keyword"
                },

                "location": {
                    "type": "keyword"
                },

                "tags": {
                    "type": "keyword"
                },

                "registration_date": {
                    "type": "date",
                    "format": "strict_date_optional_time||epoch_millis"
                },

                "last_visit": {
                    "type": "date",
                    "format": "strict_date_optional_time||epoch_millis"
                },

                "total_posts": {
                    "type": "integer"
                },

                "total_threads": {
                    "type": "integer"
                },

                "members_referred": {
                    "type": "nested",
                    "properties": {
                        "username": {
                            "type": "keyword"
                        },
                        "referral_date": {
                            "type": "date",
                            "format": "strict_date_optional_time||epoch_millis"
                        },
                        "profile_url": {
                            "type": "keyword"
                        }
                    }
                },

                "forum_reputation_score": {
                    "type": "integer"
                },

                "reaction_score": {
                    "type": "integer"
                },

                "username_history": {
                    "type": "nested",
                    "properties": {
                        "old_username": {
                            "type": "keyword"
                        },
                        "changed_on": {
                            "type": "date",
                            "format": "strict_date_optional_time||epoch_millis"
                        }
                    }
                },

                "contact_information": {
                    "type": "object",
                    "enabled": True
                },

                "time_online": {
                    "type": "keyword"
                },

                "awards": {
                    "type": "nested",
                    "properties": {
                        "award_name": {
                            "type": "keyword"
                        },
                        "award_image": {
                            "type": "keyword"
                        },
                        "awarded_on": {
                            "type": "keyword"
                        }
                    }
                },

                "metadata": {
                    "type": "object",
                    "enabled": True
                },

                "avatar_image": {
                    "type": "keyword"
                },

                "scraped_at": {
                    "type": "date"
                }
            }
        }
    }

    es.indices.create(
        index=INDEX_NAME,
        body=mapping
    )

    print(f"✅ Index '{INDEX_NAME}' created.")