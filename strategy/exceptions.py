

class LoginRequired(Exception):
    def __init__(self):
        super().__init__("Login Required")
