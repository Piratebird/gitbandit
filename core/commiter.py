# core/commiter.py
# module that handles the logic for updating or creating a file in the GitHub repository using the PyGithub library

from github import GithubException, InputGitAuthor, InputGitTreeElement
from datetime import datetime, time, timedelta
from core.date_parser import iter_dates_inclusive
import random


def update_or_create_file(
    repo,
    file_path="bandit_log.txt",
    commit_message="Automated update by gitbandit",
    content="This is an automated update by gitbandit.",
):
    """Updates an existing file or creates a new file in the repository with a commit message and content."""

    commit_message = f"Automated update to {file_path} by gitbandit"

    try:
        file_contents = repo.get_contents(file_path)
        existing_text = file_contents.decoded_content.decode("utf-8")
        new_text = existing_text + "\n" + content

        repo.update_file(
            path=file_path,
            message=commit_message,
            content=new_text,
            sha=file_contents.sha,
            branch="main",
        )
        print(f"Successfully updated '{file_path}' in the repository.")

    except GithubException as e:
        if e.status == 404:
            print(f"'{file_path}' not found. Creating a new file.")

            repo.create_file(
                path=file_path,
                message=commit_message,
                content=content,
                branch="main",
            )
            print(f"Successfully created '{file_path}' in the repository.")
        else:
            raise e
    except Exception as e:
        print(f"Error occurred while updating or creating file: {e}")


def time_travel_commits(repo, days_back, author_name, author_email):
    """Creates commits with backdated timestamps to simulate historical activity in the repository."""

    print(
        f"Initiating time travel... going back {days_back} days.(back to the future?)"
    )

    if days_back < 1:
        print("No days to travel. Aborting time travel,adios amigo.")
        return

    # Calculate the date range for the commits based on the current date and the number of days to go back
    today = datetime.now().date()
    end_date = today - timedelta(days=1)
    start_date = today - timedelta(days=days_back)
    _time_travel_commits_for_dates(
        repo, start_date, end_date, author_name, author_email
    )


# range instead of days back to allow more specific time travel,
# like between two specific dates in the past
def time_travel_commits_between(repo, start_date, end_date, author_name, author_email):
    """Creates commits with backdated timestamps between two dates, inclusively."""
    print(
        f"Initiating time travel... from {start_date.isoformat()} to {end_date.isoformat()}."
    )

    if start_date > end_date:
        print(
            "Error: Start date cannot be after end date. Aborting time travel,adios amigo."
        )
        return

    _time_travel_commits_for_dates(
        repo, start_date, end_date, author_name, author_email
    )


def _time_travel_commits_for_dates(
    repo, start_date, end_date, author_name, author_email
):
    """Create randomized commits for each date in an inclusive date range."""

    for target_date in iter_dates_inclusive(start_date, end_date):
        # my body is a machine that generates random commits
        # commiting money laundering perchance

        if random.random() < 0.1:  # 10% chance to skip a day
            print(
                f"Skipping {target_date.strftime('%Y-%m-%d')} to create a more realistic commit history."
            )
            continue

        # Random number of commits per day
        daily_commits = random.randint(1, 25)

        for _ in range(daily_commits):
            commit_date = datetime.combine(target_date, time.min) + timedelta(
                minutes=random.randint(1, 500)
            )
            # github api expects iso format for the commit date
            date_str = commit_date.strftime("%Y-%m-%dT%H:%M:%SZ")

            commit_message = f"Simulated commit for {commit_date.strftime('%Y-%m-%d')}"
            content = f"Time travel entry recorded at: {date_str}"

            # Appending a random number so multiple commits on the same day don't overwrite each other
            file_path = f"history/simulated_{commit_date.strftime('%Y_%m_%d')}_{random.randint(1000, 99999)}.txt"

            # The author object with the forged date
            author = InputGitAuthor(name=author_name, email=author_email, date=date_str)

            # Create the time travel commit with the forged date and author information
            _create_time_travel_commit(
                repo, commit_date, commit_message, content, file_path, author
            )


# creates a commit with the given content and author
def _create_time_travel_commit(
    repo, commit_date, commit_message, content, file_path, author
):
    """Create one time travel commit, refreshing the branch head before each try."""
    for attempt in range(2):
        try:
            # Get the latest commit and tree to base our new commit on
            ref = repo.get_git_ref("heads/main")
            latest_commit = repo.get_git_commit(ref.object.sha)
            base_tree = repo.get_git_tree(latest_commit.tree.sha)

            # Create a new blob with the content for the commit
            blob = repo.create_git_blob(content, "utf-8")

            # Create a new tree element for the file we want to create or update
            element = InputGitTreeElement(
                path=file_path, mode="100644", type="blob", sha=blob.sha
            )
            new_tree = repo.create_git_tree([element], base_tree)

            # Create a new commit with the forged date and author information
            new_commit = repo.create_git_commit(
                message=commit_message,
                tree=new_tree,
                parents=[latest_commit],
                author=author,
                committer=author,
            )

            # Update the branch reference to point to the new commit
            ref.edit(new_commit.sha)

            # HELL YEAH TIME TRAVEL SUCCESSFUL
            print(f"Successful time jump to {commit_date.strftime('%Y-%m-%d')}")
            return

        # If we get a non-fast-forward error, it means the branch head has changed since we last fetched it. In that case, we refresh the reference and try again.
        except GithubException as e:
            if attempt == 0 and _is_non_fast_forward_error(e):
                print("Branch head changed. Refreshing reference and retrying commit.")
                continue

            print(f"Error during time travel commit: {e}")
            return
        except Exception as e:
            print(f"Unexpected error during time travel commit: {e}")
            return


def _is_non_fast_forward_error(error):
    # Check if the error is a non-fast-forward error by looking for status code 422 and specific text in the error message.
    if getattr(error, "status", None) != 422:
        return False

    # some github api errors include a data field so get that bozo
    error_text = str(error)
    error_data = getattr(error, "data", None)
    if isinstance(error_data, dict):
        # appeend the message froom the error data to error_txt for more context
        error_text += f" {error_data.get('message', '')}"

    return "not a fast forward" in error_text.lower()
