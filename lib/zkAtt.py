from struct import pack, unpack
from datetime import datetime, date
import sys

from zkconst import *


def acmOK(self):
    command = CMD_ACK_DATA
    command_string = b""
    chksum = 0
    session_id = 0
    reply_id = 65535 - 1

    buf = self.createHeader(command, chksum, session_id, reply_id, command_string)
    self.zkclient.sendto(buf, self.address)

    try:
        self.data_recv, addr = self.zkclient.recvfrom(1024)
        self.session_id = unpack("HHHH", self.data_recv[:8])[2]
        return self.checkValid(self.data_recv)
    except:
        return False


def reverseHex(hexstr):
    """ hexstr is expected as a string like '00A1B2C3' """
    tmp = ""
    for i in reversed(range(len(hexstr) // 2)):
        tmp += hexstr[i * 2:(i * 2) + 2]
    return tmp


def zkAtt(self):
    command = CMD_ATTLOG_RRQ
    command_string = b""
    chksum = 0
    session_id = self.session_id
    reply_id = unpack("4H", self.data_recv[:8])[3]

    buf = self.createHeader(command, chksum, session_id, reply_id, command_string)
    self.zkclient.sendto(buf, self.address)

    attendance = []

    self.data_recv, addr = self.zkclient.recvfrom(1024)

    # Check for CMD_PREPARE_DATA
    if unpack("4H", self.data_recv[:8])[0] == CMD_PREPARE_DATA:
        size = unpack("I", self.data_recv[8:12])[0]

        try:
            data_recv, addr = self.zkclient.recvfrom(size)
            self.attendancedata.append(data_recv)
            acmOK(self)
        except:
            pass

        while True:
            try:
                self.data_recv, addr = self.zkclient.recvfrom(1024)
            except:
                break

            if unpack("4H", self.data_recv[:8])[0] == CMD_ACK_OK:
                break

            self.attendancedata.append(self.data_recv)

        attendancedata = b"".join(self.attendancedata)
        attendancedata = attendancedata[14:]

        while len(attendancedata) >= 40:
            uid, state, timestamp, space = unpack("24s1s4s11s", attendancedata[:40])

            ts_hex = timestamp.hex()
            ts_val = int(reverseHex(ts_hex), 16)
            dt = decode_time(ts_val)

            attendance.append((uid.decode(errors="ignore").strip("\x00"), space[0], dt))
            attendancedata = attendancedata[40:]

    return attendance


def zkclearattendance(self):
    command = CMD_CLEAR_ATTLOG
    command_string = b""
    chksum = 0
    session_id = self.session_id
    reply_id = unpack("HHHH", self.data_recv[:8])[3]

    buf = self.createHeader(command, chksum, session_id, reply_id, command_string)
    self.zkclient.sendto(buf, self.address)

    try:
        self.data_recv, addr = self.zkclient.recvfrom(1024)
        self.session_id = unpack("HHHH", self.data_recv[:8])[2]
        return self.data_recv[8:]
    except:
        return False
