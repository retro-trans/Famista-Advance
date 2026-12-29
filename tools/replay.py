"""Replay logged inputs from power-on using the current ROM. Never reads a saved CPU state."""
from session import test,seq,Path,sys
if __name__=='__main__':
    root,batch,target=sys.argv[1:4]
    start,commands=seq(Path(root),target)
    print('replaying',target,start,len(commands),commands[-2:])
    test(Path(root),batch,start,' '.join(commands))
