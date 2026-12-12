# Importing a utility must never log in or change the account.
if __name__ == "__main__":
    from tools import unfollow
    from config import file_data

    unfollow(file_data)
