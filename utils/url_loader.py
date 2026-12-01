def load_profile_urls(file_path):
    """
    Load profile URLs from a text file.
    """

    with open(file_path, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]