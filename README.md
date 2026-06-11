# Open Connected TFT


## What this is 
Documentation and example scripts for interacting with the TFT instrument cluster display found in 2018+ BMW Motorrad motorcycles using the onboard connectedride bluetooth protocol

This work has been done against a 6.5" 2019 model with the latest dealer updates.

## Requirements
The instructions here assume debian linux but are pretty univeral you may just need to translate python package versions and names (todo, proper venv) 

Hardware-wise anything with root + bluetooth should work

## Setup
Install bluez service for bluetooth, and some python libs:
```
sudo apt install -y bluez python3-dbus python3-zeroc-ice python3-gi python3-bluez pulseaudio pulseaudio-module-bluetooth ofono
```

Next enable bluez --compat mode so that we can advertise our SPP profile
```
sudo install -d /etc/systemd/system/bluetooth.service.d
printf '[Service]\nExecStart=\nExecStart=/usr/lib/bluetooth/bluetoothd --compat\n' \
  | sudo tee /etc/systemd/system/bluetooth.service.d/override.conf
sudo systemctl daemon-reload && sudo systemctl restart bluetooth
```

Set the bluetooth class of device to phone (this will let it show up in the cluster pairing menu):

`sudo hciconfig hci0 class 0x5a020c`

Now we will need to start the SPP server. This tells the cluster that we are able to speak its extended protocol:

`sudo python3 ./advertise_spp.py`

(run this in a separate tab or with screen / nohup - it will need to stay running in the background)

Start pulseaudio and ofono (TBD: this might not be necessary, but I think the TFT _does_ require us to advertise some kind of HSP + A2DP support and this works)
```
sudo systemctl start pulseaudio
sudo systemctl start ofono
```

now we can pair the PC and TFT cluster.
On the PC:
```
bluetoothctl
> agent on
> default agent
> pairable on
```

Now go to the bike, settings -> connections -> mobile device -> pair with your PC

Back on the PC you should see pairing requests.
Type "yes" and hit enter a few times as required.

NOTE the hardware address that is showing up, we will need it later.

It will be 12 digits separated by colons (:) like
`BC:75:12:34:56:78`

You can type
`trust BC:75:12:34:56:78` (with your hw addr) 
to automatically allow re-pairing in the future

Quit out of bluetoothctl now that TFT and PC are paired
`quit`

Now you should have an open connection to the TFT and you can browse extended data:
```
j@pi:~/open-connected-tft $ python cluster_dump_poc.py BC:12:34:56:78:90
  service-in (km)   7504.0
  fuel (%)          54.0
  range (km)        209.0
  speed (km/h)      0.0
  odometer (km)     63257.0
  ambient (C)       22.0
  tire front (bar)  655.35
```
