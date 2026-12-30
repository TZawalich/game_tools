from slowapi import Limiter
from slowapi.util import get_remote_address

# use clients IP to determine what is the same client. 
# Holds count in memory?
# Default limit across the board 100 reqs per min
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])
