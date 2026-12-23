from pathlib import Path
s=Path('s03.py').read_text().replace("Path('S03')","Path('S04')")
s=s[:s.index('# Profile')]+s[s.index('def stl'):s.index("if __name__")]
Path('s04.py').write_text(s)
