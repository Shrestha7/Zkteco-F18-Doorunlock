from struct import pack, unpack
from datetime import datetime, date

from zkconst import *


def zkconnect(self):
    """Start a connection with the time clock"""
    command = CMD_CONNECT
    command_string = b""     # must be bytes
    chksum = 0
    session_id = 0

    # Python 2 used:  reply_id = -1 + USHRT_MAX
    reply_id = (USHRT_MAX - 1) & 0xFFFF

    buf = self.createHeader(command, chksum, session_id, reply_id, command_string)
    self.zkclient.sendto(buf, self.address)

    try:
        self.data_recv, addr = self.zkclient.recvfrom(1024)
        self.session_id = unpack("HHHH", self.data_recv[:8])[2]
        return True
    except Exception:
        return False


def zkdisconnect(self):
    """Disconnect from the clock"""
    command = CMD_EXIT
    command_string = b""     # must be bytes
    chksum = 0
    session_id = self.session_id

    reply_id = unpack("HHHH", self.data_recv[:8])[3]

    buf = self.createHeader(command, chksum, session_id, reply_id, command_string)
    self.zkclient.sendto(buf, self.address)

    try:
        self.data_recv, addr = self.zkclient.recvfrom(1024)
        return self.checkValid(self.data_recv)
    except Exception:
        return False
