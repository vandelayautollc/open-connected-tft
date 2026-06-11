#!/usr/bin/env python3
"""
Classic SDP advertisement of c707050e- via pybluez (sdp_record_register).

This goes through BlueZ's legacy SDP-server path which actually publishes
a queryable SDP record over PSM 1. Profile1 DBus registration alone
appears to update Adapter1.UUIDs but may not serve the record the same
way the cluster expects.

Keeps a RFCOMM listener alive on the chosen channel so the cluster
can also INITIATE inbound to us if it wants.
"""
import bluetooth
import signal
import sys

UUID = "c707050e-efae-1449-3913-c191e5bb32dc"


def main():
    # On modern BlueZ, BDADDR_ANY trips up sdp_advertise_service. Pull the
    # actual hci0 address out of `hciconfig hci0`.
    import re, subprocess
    out = subprocess.check_output(["hciconfig", "hci0"], text=True)
    m = re.search(r"BD Address:\s*([0-9A-F:]+)", out)
    bd = m.group(1) if m else ""
    print(f"Binding to local BD addr {bd!r}")
    server = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
    server.bind((bd, bluetooth.PORT_ANY))
    server.listen(1)
    chan = server.getsockname()[1]

    bluetooth.advertise_service(
        server,
        "BMW Motorrad Connected",
        service_id=UUID,
        service_classes=[UUID, bluetooth.SERIAL_PORT_CLASS],
        profiles=[bluetooth.SERIAL_PORT_PROFILE],
    )
    print(f"Advertising {UUID} on RFCOMM channel {chan}")
    print("Re-pair from cluster now; Ctrl-C to stop.")

    def stop(*_):
        print("\nStopping, closing socket")
        try:
            server.close()
        except Exception:
            pass
        sys.exit(0)

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    while True:
        try:
            client, info = server.accept()
            print(f"Inbound from {info}")
            # Don't actually read — this is just to keep the listener alive
            # so the cluster has something to bind if it wants to.
            client.close()
        except OSError:
            break


if __name__ == "__main__":
    main()
