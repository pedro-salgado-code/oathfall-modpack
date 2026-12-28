import sys; sys.path.insert(0, "/tmp/sl")
from film import *
x("key", "F1"); x("key", "F5"); time.sleep(1)
cast_all(sys.argv[1])
x("key", "F5"); time.sleep(.5); x("key", "F5"); time.sleep(.5); x("key", "F1")
