import sys
sys.path.insert(0, r"C:\Users\marco\Downloads\projeto_meu_git")
from scripts.generate_stats import build
build({"weeks": [[("Python", 12, ""), ("Jupyter", 8, "")], [("SQL", 5, ""), ("R", 2, "")], [("Shell", 3, ""), ("HTML", 4, "")], [("CSS", 6, ""), ("JS", 7, "")], [("Git", 9, ""), ("Docker", 10, "")]], "repos": 28, "stars": 40, "followers": 15}, False)
print("SUCCESS")
print("SUCCESS")