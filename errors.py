"""
SemanticError — хэлний гүйцэтгэлийн алдааны мессеж.
Хаана (where) + яагаад (why) гэдгийг тодорхой мэдэгдэнэ.
"""


class SemanticError(Exception):
    def __init__(self, message: str, where: str = ""):
        self.where   = where
        self.message = message
        full = f"[Алдаа] {where}: {message}" if where else f"[Алдаа] {message}"
        super().__init__(full)
