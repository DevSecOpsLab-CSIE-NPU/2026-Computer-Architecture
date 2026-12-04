from pathlib import Path
import difflib, sys
dest=Path(sys.argv[1])
original=dest/'init.original.php'
data=original.read_bytes()
old=b"$_SESSION['maxCycle']=2000;"
new=b"$_SESSION['maxCycle']=4096;"
assert data.count(old)==1 and new not in data
candidate=data.replace(old,new)
assert candidate.replace(new,old)==data
(dest/'init.php').write_bytes(candidate)
diff=difflib.unified_diff(data.decode().replace("\r\n","\n").splitlines(True),candidate.decode().replace("\r\n","\n").splitlines(True),
                         'a/www/src/init.php','b/www/src/init.php')
(dest.parent/'maxCycle.diff').write_text(''.join(diff),encoding='utf-8')
original.unlink()
