# core/commiter.py
# module that handles the logic for updating or creating a file in the GitHub repository using the PyGithub library

from github import GithubException, InputGitAuthor, InputGitTreeElement
from datetime import datetime, timedelta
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

    # 1. Grab the branch reference once before starting the loop
    try:
        ref = repo.get_git_ref("heads/main")
    except GithubException as e:
        print(f"Error getting branch ref: {e}. Make sure the 'main' branch exists.")
        return

    # loop back to the oldest day and create a commit for each day
    for day in range(days_back, 0, -1):
        if random.random() < 0.1:  # 10% chance to skip a day
            print(f"Skipping day {day} to create a more realistic commit history.")
            continue

        # Random number of commits per day
        daily_commits = random.randint(1, 25)

        for _ in range(daily_commits):
            commit_date = (
                datetime.now()
                - timedelta(days=day)
                + timedelta(minutes=random.randint(1, 500))
            )
            # github api expects iso format for the commit date
            date_str = commit_date.strftime("%Y-%m-%dT%H:%M:%SZ")

            commit_message = f"Simulated commit for {commit_date.strftime('%Y-%m-%d')}"
            content = f"Time travel entry recorded at: {date_str}"

            # Appending a random number so multiple commits on the same day don't overwrite each other
            file_path = f"history/simulated_{commit_date.strftime('%Y_%m_%d')}_{random.randint(1000, 99999)}.txt"

            # The author object with the forged date
            author = InputGitAuthor(name=author_name, email=author_email, date=date_str)

            try:
                # 2. Get the latest commit and its tree structure from the branch
                latest_commit = repo.get_git_commit(ref.object.sha)
                base_tree = repo.get_git_tree(latest_commit.tree.sha)

                # 3. Create a blob (the actual file content)
                blob = repo.create_git_blob(content, "utf-8")

                # 4. Create a tree element mapping the file path to the blob, then build the new tree
                element = InputGitTreeElement(
                    path=file_path, mode="100644", type="blob", sha=blob.sha
                )
                new_tree = repo.create_git_tree([element], base_tree)

                # 5. Create the actual commit using the customized author/committer data
                new_commit = repo.create_git_commit(
                    message=commit_message,
                    tree=new_tree,
                    parents=[latest_commit],
                    author=author,
                    committer=author,
                )

                # 6. Fast-forward the branch reference to point to our newly forged commit
                ref.edit(new_commit.sha)

                print(f"Successful time jump to {commit_date.strftime('%Y-%m-%d')}")

            except GithubException as e:
                print(f"Error during time travel commit: {e}")
            except Exception as e:
                print(f"Unexpected error during time travel commit: {e}")
