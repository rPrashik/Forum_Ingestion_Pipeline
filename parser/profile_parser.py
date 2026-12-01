import re
from datetime import datetime
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from zoneinfo import ZoneInfo

from configs.settings import BASE_URL


def parse_referrals(session, referral_url):
    """
    Fetch and parse all referred users.
    """

    referrals = []

    if not referral_url:
        return referrals

    # Convert relative URL to absolute
    if referral_url.startswith("/"):
        referral_url = "https://raidforums.as" + referral_url

    response = session.get(referral_url)

    if response.status_code != 200:
        return referrals

    soup = BeautifulSoup(response.text, "html.parser")


    rows = soup.select("table.tborder tr")[2:]

    for row in rows:

        cols = row.find_all("td")

        if len(cols) != 2:
            continue

        user_link = cols[0].find("a")

        username = (
            user_link.get_text(strip=True)
            if user_link else None
        )

        profile_url = (
            user_link["href"]
            if user_link else None
        )

        date_text = cols[1].get_text(strip=True)

        try:
            referral_date = (
                datetime.strptime(
                    date_text,
                    "%m-%d-%Y, %I:%M %p"
                )
                .replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                .isoformat()
            )

        except Exception:
            referral_date = None


        referrals.append({
            "username": username,
            "referral_date": referral_date,
            "profile_url": profile_url
        })

    return referrals








def parse_username_history(session, history_url):
    history = []

    if not history_url:
        return history

    # Convert relative URL to absolute
    if history_url.startswith("/"):
        history_url = "https://raidforums.as" + history_url
    elif not history_url.startswith("http"):
        history_url = "https://raidforums.as/" + history_url

    response = session.get(history_url)


    if response.status_code != 200:
        return history

    soup = BeautifulSoup(response.text, "html.parser")

    table = soup.find("table")

    if not table:
        return history

    rows = table.find_all("tr")

    for row in rows:

        cols = row.find_all("td")

        if len(cols) < 2:
            continue

        old_username = cols[0].get_text(strip=True)
        date_text = cols[1].get_text(strip=True)

        # Skip header row
        if old_username == "Old Username":
            continue

        try:
            changed_on = (
                datetime.strptime(
                    date_text,
                    "%m-%d-%Y, %I:%M %p"
                )
                .replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                .isoformat()
            )
        except Exception:
            changed_on = None


        history.append({
            "old_username": old_username,
            "changed_on": changed_on
        })

    return history









def parse_reputation_details(session, reputation_url):

    reputation_details = {
        "summary_stats": {},
        "breakdown": {},
        "reputation_logs": []
    }

    if not reputation_url:
        return reputation_details


    if reputation_url.startswith("/"):
        reputation_url = BASE_URL + reputation_url


    print("Fetching reputation URL:", reputation_url)
    response = session.get(
        reputation_url,
        timeout=20
    )

    if response.status_code != 200:
        return reputation_details


    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )


    page_text = soup.get_text(
        " ",
        strip=True
    )


    # Total Reputation
    total = re.search(
        r"Total Reputation:\s*([\d,]+)",
        page_text
    )

    reputation_details["summary_stats"]["total_score"] = (
        int(total.group(1).replace(",", ""))
        if total
        else 0
    )


    # Reputation from Members
    members = re.search(
        r"Reputation from Members:\s*(\d+)",
        page_text
    )

    reputation_details["summary_stats"]["reputation_from_members"] = (
        int(members.group(1))
        if members
        else 0
    )


    # Reputation from Posts
    posts = re.search(
        r"Reputation from Posts:\s*(\d+)",
        page_text
    )

    reputation_details["summary_stats"]["reputation_from_posts"] = (
        int(posts.group(1))
        if posts
        else 0
    )


    # Breakdown
    breakdown = {
        "positives": {},
        "neutrals": {},
        "negatives": {}
    }

    periods = [
        ("Last week", "last_week"),
        ("Last month", "last_month"),
        ("Last 6 months", "last_6_months"),
        ("All Time", "all_time")
    ]

    for label, key in periods:

        match = re.search(
            rf"{re.escape(label)}\s+(\d+)\s+(\d+)\s+(\d+)",
            page_text
        )

        if match:
            breakdown["positives"][key] = int(match.group(1))
            breakdown["neutrals"][key] = int(match.group(2))
            breakdown["negatives"][key] = int(match.group(3))
        else:
            breakdown["positives"][key] = 0
            breakdown["neutrals"][key] = 0
            breakdown["negatives"][key] = 0

    reputation_details["breakdown"] = breakdown

    # -----------------------------
    # Reputation Logs
    # -----------------------------
    logs = []
    page = 1

    while True:

        if page == 1:
            url = reputation_url
        else:
            separator = "&" if "?" in reputation_url else "?"
            url = f"{reputation_url}{separator}page={page}"

        print("Fetching reputation URL:", url)
        try:
            response = session.get(
                url,
                timeout=(10, 30)
            )

        except Exception as e:

            print(
                f"Reputation page failed: {url} -> {e}"
            )
            break


        if response.status_code != 200:
            break

        soup = BeautifulSoup(response.text, "html.parser")

        print("Finding reputation rows...")
        comment_rows = soup.find_all(
            "td",
            class_=lambda c: c and "trow_reputation_" in c
        )
        print(f"Page {page}: {len(comment_rows)} entries")
        print("Finding reputation rows...")

        comment_rows = soup.find_all(
            "td",
            class_=lambda c: c and "trow_reputation_" in c
        )

        print(
            "Reputation rows found:",
            len(comment_rows)
        )


        # No reputation entries => no more pages
        if not comment_rows:
            break

        for row in comment_rows:

            rep_id = row.get("id")

            user_link = row.find(
                "a",
                href=lambda h: h and "/User-" in h
            )

            forum_username = (
                user_link.get_text(strip=True)
                if user_link else None
            )

            profile_url = (
                user_link["href"]
                if user_link else None
            )

            rep_link = row.find(
                "a",
                href=lambda h: h and "reputation.php?uid=" in h
            )

            forum_username_reputation = 0

            if rep_link:
                strong = rep_link.find("strong")
                if strong:
                    try:
                        forum_username_reputation = int(
                            strong.get_text(strip=True).replace(",", "")
                        )
                    except Exception:
                        pass

            event_timestamp = None

            small = row.find("span", class_="smalltext")

            if small:
                m = re.search(
                    r"Last updated\s+(.+)",
                    small.get_text(" ", strip=True)
                )

                if m:
                    try:
                        event_timestamp = (
                            datetime.strptime(
                                m.group(1).strip(),
                                "%m-%d-%Y, %I:%M %p"
                            )
                            .replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                            .isoformat()
                        )
                    except Exception:
                        pass

            rating_type = None
            rating_value = 0
            comment_text = None

            rating = row.find_all(
                "strong",
                class_=re.compile(r"^reputation_")
            )

            if len(rating) >= 2:

                rating_text = rating[1].get_text(" ", strip=True)

                m = re.search(
                    r"(Positive|Neutral|Negative)\s+\(([+-]?\d+)\):",
                    rating_text
                )

                if m:
                    rating_type = m.group(1)
                    rating_value = int(m.group(2))

                comment_text = rating[1].parent.get_text(" ", strip=True)

                comment_text = re.sub(
                    r".*?(Positive|Neutral|Negative)\s+\([+-]?\d+\):",
                    "",
                    comment_text,
                    flags=re.S
                ).strip()

            logs.append({
                "reputation_id": rep_id,
                "forum_username": forum_username,
                "rating_type": rating_type,
                "rating_value": rating_value,
                "comment_text": comment_text,
                "event_timestamp": event_timestamp,
                "source_thread_url": None,
                "profile_url": profile_url,
                "forum_username_reputation": forum_username_reputation
            })

        # Stop if this page has fewer than 15 entries
        if len(comment_rows) < 15:
            break

        page += 1

    reputation_details["reputation_logs"] = logs

    return reputation_details







def parse_profile(session, soup, profile_url):
    """
    Parse a Raid Forums profile page and return a dictionary.
    """

    profile = {}



    # Username
    username = soup.select_one(".profile__user-basic-info .profile__username")
    profile["username"] = (
        username.get_text(strip=True)
        if username
        else None
    )



    # Role / Rank
    rank_img = soup.select_one(".profile__short-info img")

    if rank_img:
        profile["role_rank"] = (
            rank_img["src"]
            .split("/")[-1]
            .split(".")[0]
            .upper()
        )
    else:
        profile["role_rank"] = None



    # Extract sidebar text
    sidebar = soup.select_one(".profile__short-info")

    sidebar_text = sidebar.get_text(" ", strip=True) if sidebar else ""



    # Registration Date

    def format_registration_date(date_str):
        try:
            return (
                datetime.strptime(date_str, "%m-%d-%Y")
                .replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                .isoformat()
            )
        except ValueError:
            return date_str

    joined = re.search(
        r"Joined:\s*(.*?)\s*Time Spent Online",
        sidebar_text
    )

    profile["registration_date"] = (
        format_registration_date(joined.group(1).strip())
        if joined
        else None
    )




    # Time Spent Online
    online = re.search(
        r"Time Spent Online:\s*(.*?)\s*User Identifier",
        sidebar_text
    )

    profile["time_spent_online"] = (
        online.group(1).strip()
        if online
        else None
    )



    # User Identifier
    uid = re.search(
        r"User Identifier:\s*(\d+)",
        sidebar_text
    )

    permalink = soup.find("a", string=lambda s: s and "Copy Profile Permalink" in s)

    profile["platform_user_id"] = {
        "id": int(uid.group(1)) if uid else None,
        "platform_user_url": permalink["href"] if permalink else None
    }
    profile["profile_url"] = profile_url



    # Username Changes
    changes = re.search(
        r"Username Changes:\s*(\d+)",
        sidebar_text
    )

    profile["username_changes"] = (
        int(changes.group(1))
        if changes
        else 0
    )
    history_link = soup.find(
        "a",
        href=lambda href: href and "usernamehistory" in href.lower()
    )

    if history_link:
        profile["username_history"] = parse_username_history(
            session,
            history_link["href"]
        )
    else:
        profile["username_history"] = []




    # Members Referred
    profile["members_referred"] = []

    referral_link = soup.find(
        "a",
        href=lambda href: href and "referral" in href.lower()
    )

    if referral_link:
        profile["members_referred"] = parse_referrals(
            session,
            referral_link["href"]
        )



    # Main Statistics
    main = soup.select_one(".profile__main-info")

    main_text = main.get_text(" ", strip=True) if main else ""


    threads_match = re.search(
        r"Total Threads:\s*\d+\s*\(([\d.]+)\s*threads per day\s*\|\s*([\d.]+)\s*percent of total threads\)",
        main_text,
        re.DOTALL
    )


    if threads_match:
        profile["threads_per_day"] = float(threads_match.group(1))
        profile["percent_of_total_threads"] = float(threads_match.group(2))


    posts_match = re.search(
        r"Total Posts:\s*\d+\s*\(([\d.]+)\s*posts per day\s*\|\s*([\d.]+)\s*percent of total posts\)",
        main_text,
        re.DOTALL
    )

    if posts_match:
        profile["posts_per_day"] = float(posts_match.group(1))
        profile["percent_of_total_posts"] = float(posts_match.group(2))

    stats_table = None

    if main:
        for table in main.find_all("table"):
            heading = table.find("strong")

            if heading and "Forum Statistics" in heading.get_text(strip=True):
                stats_table = table
                break


    threads_link = None
    posts_link = None

    if stats_table:

        for a in stats_table.find_all("a", href=True):

            if "finduserthreads" in a["href"]:
                threads_link = a

            elif "search?action=finduser&" in a["href"]:
                posts_link = a


    if threads_link:
        profile["user_threads_url"] = urljoin(BASE_URL, threads_link["href"])

    if posts_link:
        profile["user_posts_url"] = urljoin(BASE_URL, posts_link["href"])



    # Total Threads
    threads = re.search(
        r"Total Threads:\s*(\d+)",
        main_text
    )

    profile["total_threads"] = (
        int(threads.group(1))
        if threads
        else 0
    )



    # Total Posts
    posts = re.search(
        r"Total Posts:\s*(\d+)",
        main_text
    )

    profile["total_posts"] = (
        int(posts.group(1))
        if posts
        else 0
    )



    # Reputation
    main_text = soup.get_text(" ", strip=True)
    reputation = re.search(
        r"Reputation:\s*(-?[\d,]+)",
        main_text
    )




    reputation_link = None

    for a in soup.find_all("a", href=True):
        href = a["href"]

        if href.startswith("/reputation.php?uid="):
            reputation_link = a
            break


    if reputation_link:
        profile["reputation_details"] = parse_reputation_details(
            session,
            reputation_link["href"]
        )
    else:
        print("Reputation link NOT found")
        profile["reputation_details"] = {}



    profile["forum_reputation_score"] = (
        int(reputation.group(1).replace(",", ""))
        if reputation
        else 0
    )



    # Reaction Score
    reaction = re.search(
        r"Reaction Score:\s*(-?\d+)",
        main_text
    )

    profile["reaction_score"] = (
        int(reaction.group(1))
        if reaction
        else 0
    )



    # Last Visited
    def format_last_visit(date_str):
        try:
            return (
                datetime.strptime(date_str, "%m-%d-%Y, %I:%M %p")
                .replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                .isoformat()
            )
        except Exception:
            return date_str



    status_box = soup.select_one(".profile__online-status")
    profile["last_visit"] = None
    profile["last_visit_relative"] = None

    if status_box:

        text = status_box.get_text(" ", strip=True)

        m = re.search(
            r"Last Visit:\s*([0-9\-:, ]+[AP]M|Hidden)",
            text
        )

        if m:

            value = m.group(1).strip()

            if value != "Hidden":
                profile["last_visit"] = format_last_visit(value)

            profile["last_visit_relative"] = value




    # Avatar URL
    avatar = soup.select_one(".profile__user-avatar img")

    profile["avatar_image"] = (
        avatar["src"]
        if avatar
        else None
    )



    #Active Status
    status = soup.select_one(".profile__online-status .online")

    profile["status"] = (
        status.get_text(strip=True)
        if status
        else "Offline"
    )



    # Awards
    profile["awards"] = []
    award_rows = soup.select("tbody[id^='ougcAwardsProfileTable'] > tr")


    for row in award_rows:

        award_link = row.select_one("a")
        award_img = row.select_one("img")
        date_td = row.select_one("td[align='right']")

        profile["awards"].append({
            "award_name": award_link.get("title") if award_link else None,
            "award_image": award_img.get("src") if award_img else None,
            "awarded_on": date_td.get_text(strip=True) if date_td else None
        })




    return profile
