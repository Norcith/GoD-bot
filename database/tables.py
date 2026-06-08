from .control import Table
from config import variables

db = Table("main", defaults=variables)
wins = Table("wins")    