import sys; sys.path.insert(0,'.')
from ui import ui
r=ui("run", command='whoami /groups | findstr /i "S-1-16"', cwd=r"C:/Users/ZhengP/.structcad", timeout=10)
print(r['returncode'], r['stdout'][:300], r['stderr'][:200])
r=ui("run", command='"C://Users//ZhengP//.workbuddy//binaries//python//versions//3.13.12//python.exe" -V', cwd=r"C:/Users/ZhengP/.structcad", timeout=10)
print(r)
