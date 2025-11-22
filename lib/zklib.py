from socket import socket, AF_INET, SOCK_DGRAM
import sys
import select
import errno
import time

from struct import pack, unpack
from datetime import datetime, date

from zkconnect import *
from zkdoor import *
from zkAtt import *


class ZKLib:
    def __init__(self, ip, port):
        self.address = (ip, port)
        self.zkclient = socket(AF_INET, SOCK_DGRAM)
        self.zkclient.settimeout(3)
        self.session_id = 0
        self.userdata = []
        self.attendancedata = []
        self.data_recv = b""

    def createChkSum(self, p):
        """ Calculate checksum (expects `p` as bytes or tuple of ints) """
        if isinstance(p, bytes):
            p = list(p)

        l = len(p)
        chksum = 0
        USHRT_MAX = 65535

        idx = 0
        while l > 1:
            chksum += unpack('H', pack('BB', p[idx], p[idx + 1]))[0]
            if chksum > USHRT_MAX:
                chksum -= USHRT_MAX
            idx += 2
            l -= 2

        if l:
            chksum += p[-1]

        while chksum > USHRT_MAX:
            chksum -= USHRT_MAX

        chksum = ~chksum & 0xFFFF
        return pack('H', chksum)

    def createHeader(self, command, chksum, session_id, reply_id, command_string):
        if isinstance(command_string, str):
            command_string = command_string.encode()

        buf = pack('HHHH', command, chksum, session_id, reply_id) + command_string
        raw = unpack('%dB' % len(buf), buf)

        chksum = unpack('H', self.createChkSum(raw))[0]
        reply_id = (reply_id + 1) & 0xFFFF

        return pack('HHHH', command, chksum, session_id, reply_id) + command_string

    def checkValid(self, reply):
        cmd = unpack('HHHH', reply[:8])[0]
        return cmd == CMD_ACK_OK

    def connect(self):
        return zkconnect(self)

    def disconnect(self):
        return zkdisconnect(self)

    def door(self):
        return zkdoor(self)

    def osdoor(self):
        return zkos(self)

    def extendFormat(self):
        return zkextendfmt(self)

    def extendOPLog(self, index=0):
        return zkextendoplog(self, index)

    def platform(self):
        return zkplatform(self)

    def fmdoor(self):
        return zkplatformdoor(self)

    def workCode(self):
        return zkworkcode(self)

    def ssr(self):
        return zkssr(self)

    def pinWidth(self):
        return zkpinwidth(self)

    def faceFunctionOn(self):
        return zkfaceon(self)

    def serialNumber(self):
        return zkserialnumber(self)

    def deviceName(self):
        return zkdevicename(self)

    def enableDevice(self):
        return zkenabledevice(self)

    def disableDevice(self):
        return zkdisabledevice(self)

    def restartDevice(self):
        return zkrestart(self)

    def poweroffDevice(self):
        return zkpoweroff(self)

    def getUser(self):
        return zkgetuser(self)

    def setUser(self, uid, userid, name, password, role):
        return zksetuser(self, uid, userid, name, password, role)

    def clearUser(self):
        return zkclearuser(self)

    def clearAdmin(self):
        return zkclearadmin(self)

    def getAttendance(self):
        return zkgetattendance(self)

    def clearAttendance(self):
        return zkclearattendance(self)

    def setTime(self, t):
        return zksettime(self, t)

    def getTime(self):
        return zkgettime(self)

    def prepareData(self):
        return zkprepare(self)

    def refreshData(self):
        return zkrefreshdata(self)

    def freeData(self):
        return zkfreedata(self)

    def reboot(self):
        return zkrestart(self)

    def testatt(self):
        return zkAtt(self)
