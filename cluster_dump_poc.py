#!/usr/bin/env python3

import os
import sys
import socket
import threading
import Ice

# open a bluetooth connection to the cluster - RFCOMM seems to use channel 5
rf = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
rf.connect((sys.argv[1], 5))
rf.sendall(b"IceP" + bytes([1, 0, 1, 0, 3, 0, 14, 0, 0, 0]))

# bluetooth to TCP socket for ice
def pump(a, b):
    try:
        for d in iter(lambda: a.recv(4096), b""): b.sendall(d)
    except OSError: pass

def bridge():
    tcp, _ = srv.accept()
    threading.Thread(target=pump, args=(rf, tcp), daemon=True).start()
    threading.Thread(target=pump, args=(tcp, rf), daemon=True).start()

srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1)
port = srv.getsockname()[1]
threading.Thread(target=bridge, daemon=True).start()

# connect ice to TCP socket
Ice.loadSlice("--underscore", [os.path.join(os.path.dirname(os.path.abspath(__file__)), "connectedride-6_5-v1.ice")])
import ConnectedRide as C

comm = Ice.initialize()
base = comm.stringToProxy("ConnectedRide/SessionFactory:tcp -h 127.0.0.1 -p %d" % port)
sf = C.SessionFactory_VehiclePrx.uncheckedCast(base.ice_encodingVersion(Ice.Encoding_1_0))
cb = C.MotorbikeDataService_AppPrx.uncheckedCast(comm.stringToProxy("open-connected-tft"))
session = sf.createDataSession(cb, b"")
mbds = C.MotorbikeDataService_VehiclePrx.uncheckedCast(base.ice_identity(session.ice_getIdentity()).ice_encodingVersion(Ice.Encoding_1_1))

# build the request - see connectedride ice file for definitions
mask = C.MotorbikeData()

mask.system = C.MotorbikeDataSystem()
mask.system.distanceToNextService = C.Km()

mask.energy = C.MotorbikeDataEnergy()
mask.energy.energyLevel = C.Percent()
mask.energy.range       = C.Km()

mask.riding = C.MotorbikeDataRiding()
mask.riding.vehicleSpeed = C.Kmh()
mask.riding.totalMileage = C.Km()

mask.sensors = C.MotorbikeDataSensors()
mask.sensors.outsideTemperature = C.Celsius()
mask.sensors.tirePressureFront  = C.Bar()

# make the request
reply = mbds.get(mask)

# step through the response
def iceunpack(group, leaf):
    wrapper = getattr(group, leaf, Ice.Unset)
    v = getattr(wrapper, "value", Ice.Unset)
    return "(empty)" if v is Ice.Unset else round(v, 2)

print("  service-in (km)  ", iceunpack(reply.system,  "distanceToNextService"))
print("  fuel (%)         ", iceunpack(reply.energy,  "energyLevel"))
print("  range (km)       ", iceunpack(reply.energy,  "range"))
print("  speed (km/h)     ", iceunpack(reply.riding,  "vehicleSpeed"))
print("  odometer (km)    ", iceunpack(reply.riding,  "totalMileage"))
print("  ambient (C)      ", iceunpack(reply.sensors, "outsideTemperature"))
print("  tire front (bar) ", iceunpack(reply.sensors, "tirePressureFront"))

sys.stdout.flush()
os._exit(0)
