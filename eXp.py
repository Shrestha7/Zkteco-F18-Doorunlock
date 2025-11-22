import json
import os
import sys

# Allow EXE to find lib folder
if getattr(sys, 'frozen', False):  
    base_path = sys._MEIPASS
else:
    base_path = os.path.dirname(os.path.abspath(__file__))

sys.path.append(os.path.join(base_path, "lib"))

from lib.zklib import ZKLib


def load_config():
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
    
    if not os.path.exists(config_path):
        raise FileNotFoundError("config.json not found!")

    with open(config_path, "r") as f:
        return json.load(f)


def main():
    cfg = load_config()

    ip = cfg["device_ip"]
    port = cfg["device_port"]

    zk = ZKLib(ip, port)

    print("Connecting...")
    ret = zk.connect()
    print("Connection:", ret)

    if ret:
        print("Opening Door:", zk.door())
        print("Disconnect:", zk.disconnect())
    else:
        print("Failed to connect.")


if __name__ == "__main__":
    main()

# pyinstaller --onefile --windowed --name DoorOpener --icon=door.ico --add-data "lib;lib" eXp.py