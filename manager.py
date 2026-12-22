#!/usr/bin/env python3

import json
import os
import subprocess
import time
import uuid

PORT = 5000
UUID = os.environ.get("VLESS_UUID", "")
WS_PATH = os.environ.get("XRAY_WS_PATH", "/@amine_dz505")

XRAY_BIN = "/usr/local/bin/xray"
CONFIG_PATH = "/usr/local/etc/xray/config.json"


def log(message):
    print(f"[VLESS] {message}", flush=True)


def main():
    try:
        uuid.UUID(UUID)
    except ValueError:
        raise SystemExit("ERROR: Set VLESS_UUID to a valid UUID")

    config = {
        "log": {
            "loglevel": "warning"
        },
        "inbounds": [
            {
                "listen": "127.0.0.1",
                "port": PORT,
                "protocol": "vless",
                "settings": {
                    "clients": [
                        {
                            "id": UUID
                        }
                    ],
                    "decryption": "none"
                },
                "streamSettings": {
                    "network": "ws",
                    "security": "none",
                    "wsSettings": {
                        "path": WS_PATH
                    }
                }
            }
        ],
        "outbounds": [
            {
                "protocol": "freedom",
                "tag": "direct"
            },
            {
                "protocol": "blackhole",
                "tag": "block"
            }
        ]
    }

    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)

    with open(CONFIG_PATH, "w", encoding="utf-8") as file:
        json.dump(config, file, indent=2)

    subprocess.run(
        [XRAY_BIN, "run", "-test", "-config", CONFIG_PATH],
        check=True
    )

    log("VLESS configuration validated")

    while True:
        process = subprocess.Popen(
            [XRAY_BIN, "run", "-config", CONFIG_PATH]
        )

        exit_code = process.wait()

        log(f"Xray exited with code {exit_code}; restarting in 2 seconds")
        time.sleep(2)


if __name__ == "__main__":
    main()
