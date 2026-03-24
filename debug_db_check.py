import os
p='evoting.db'
if os.path.exists(p):
    print('FOUND',p,os.path.getsize(p),'bytes')
else:
    print('MISSING',p)
