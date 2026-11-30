import os

# Tests never touch the network or a real database.
os.environ["KAVACH_ONLINE_LINK_CHECKS"] = "0"
os.environ["DATABASE_URL"] = ""
