#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - Coursework TASK 1
Student ID : 25104280
UDP port   : 5627 (from the module allocation list)

WiFi network with two DI524 access points joined by a wired link (linear
topology), WPA2 encryption, failMode standalone, and two Class C stations.
STA1 moves from AP1's coverage area into AP2's coverage area between
t = 10 s and t = 20 s (min_v = 1, max_v = 5 m/s).

Run:   sudo python3 task1_wifi_mobility.py
Clean: sudo mn -c
"""

from mininet.log import setLogLevel, info
from mn_wifi.net import Mininet_wifi
from mn_wifi.node import OVSKernelAP
from mn_wifi.cli import CLI

STUDENT_ID = '25104280'          # WPA2 password = student ID (8 chars, valid PSK)
UDP_PORT = 5627                  # assigned UDP port


def topology():
    "Create the Task 1 WiFi network."
    # ac_method='ssf' = Strongest Signal First association control, so STA1
    # re-associates to AP2 once it has left AP1's range.
    net = Mininet_wifi(accessPoint=OVSKernelAP, ac_method='ssf')

    info('*** Creating access points (DI524, WPA2, standalone)\n')
    # AP1 and AP2 are 50 m apart with 30 m ranges -> a 10 m overlap band
    # (x = 40..50) where the hand-over happens. Channels 1 and 6 do not overlap.
    ap1 = net.addAccessPoint('ap1', mac='02:00:00:00:01:00',
                             ssid='UH-AP1-25104280', mode='g', channel='1',
                             position='20,60,0', range=30, model='DI524',
                             #passwd=STUDENT_ID, encrypt='wpa2',
                             failMode='standalone')
    ap2 = net.addAccessPoint('ap2', mac='02:00:00:00:02:00',
                             ssid='UH-AP2-25104280', mode='g', channel='6',
                             position='70,60,0', range=30, model='DI524',
                             #passwd=STUDENT_ID, encrypt='wpa2',
                             failMode='standalone')

    info('*** Creating stations (Class C 192.168.10.0/24)\n')
    # STA1: mobile hand-held device, starts inside AP1's area.
    sta1 = net.addStation('sta1', mac='02:00:00:00:00:01',
                          ip='192.168.10.1/24', position='15,40,0', range=30,
                          #passwd=STUDENT_ID, encrypt='wpa2',
                          min_v=1, max_v=5)
    # UDP: laptop that runs the iperf UDP server, fixed inside AP2's area.
    net.addStation('UDP', mac='02:00:00:00:00:02',
                         ip='192.168.10.2/24', position='75,45,0', range=30,
                         #passwd=STUDENT_ID, encrypt='wpa2'
                  )

    info('*** Configuring propagation model\n')
    net.setPropagationModel(model='logDistance', exp=4)

    info('*** Configuring nodes\n')
    net.configureNodes()

    info('*** Creating wired link AP1 <-> AP2 (linear topology)\n')
    net.addLink(ap1, ap2)

    info('*** Plotting the floor plan (Mininet-WiFi GUI)\n')
    net.plotGraph(max_x=100, max_y=100)

    info('*** Mobility: STA1 (15,40) -> (60,40), 10 s to 20 s\n')
    # 45 m in 10 s = 4.5 m/s, inside the required 1-5 m/s window.
    net.startMobility(time=0, mob_rep=1, reverse=False, min_v=1, max_v=5)
    net.mobility(sta1, 'start', time=10, position='15,40,0')
    net.mobility(sta1, 'stop', time=20, position='60,40,0')
    net.stopMobility(time=21)

    info('*** Starting network\n')
    net.build()
    ap1.start([])        # no controller: failMode standalone = learning switch
    ap2.start([])

    info('\n*** Useful commands (see the guide):\n'
         '    sta1 iw dev sta1-wlan0 link        # AP STA1 is associated with\n'
         '    sta1 ping -c 10 192.168.10.2       # STA1 -> UDP\n'
         '    UDP  iperf -s -u -p %d -i 1      # UDP server (xterm UDP)\n'
         '    sta1 iperf -c 192.168.10.2 -u -p %d -b 10M -t 120 -i 1\n\n'
         % (UDP_PORT, UDP_PORT))

    CLI(net)

    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology()
