#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - Coursework TASK 2
Student ID : 25104280
TCP pair   : client H2 -> server Server 2, TCP port 1171 (allocation list)

Connects the old building (Lecture Rooms A-D), the new building (Lecture
Rooms E-F) and the Server Room with a RING of OpenFlow 1.3 switches - one
switch per room - controlled remotely by ONOS.

  s1(Room A) - s2(Room B) - s3(Room C) - s4(Room D) - s5(Server Room)
       |                                                    |
  s7(Room E) -------------- s6(Room F) ---------------------+
  (s7 also links back to s1 to close the ring)

Every host is on the Class B network 172.16.0.0/16.

Start ONOS first (cd $ONOS_ROOT ; runsdn), activate the apps, then:
Run:   sudo python3 task2_onos_ring.py   [ONOS_IP]   (default 127.0.0.1)
Clean: sudo mn -c
"""

import sys

from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info

ONOS_IP = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
ONOS_PORT = 6653           # OpenFlow port ONOS listens on (older builds: 6633)
LINK_BW = 100              # Mbit/s on every link (campus access/uplink speed)

# name, IP (/16), MAC, room, switch index
HOSTS = [
    ('h1', '172.16.1.10/16', '00:00:00:00:01:10', 'Lecture Room A', 1),
    ('h2', '172.16.2.10/16', '00:00:00:00:02:10', 'Lecture Room B', 2),
    ('h3', '172.16.3.10/16', '00:00:00:00:03:10', 'Lecture Room C', 3),
    ('h4', '172.16.4.10/16', '00:00:00:00:04:10', 'Lecture Room D', 4),
    ('h5', '172.16.5.10/16', '00:00:00:00:05:10', 'Lecture Room E', 7),
    ('h6', '172.16.6.10/16', '00:00:00:00:06:10', 'Lecture Room F', 6),
    ('server1', '172.16.100.1/16', '00:00:00:00:64:01', 'Server Room', 5),
    ('server2', '172.16.100.2/16', '00:00:00:00:64:02', 'Server Room', 5),
]

SWITCH_ROOMS = {1: 'Lecture Room A', 2: 'Lecture Room B', 3: 'Lecture Room C',
                4: 'Lecture Room D', 5: 'Server Room', 6: 'Lecture Room F',
                7: 'Lecture Room E'}

# Ring order: A - B - C - D - Server Room - F - E - back to A
RING = [1, 2, 3, 4, 5, 6, 7]


def campus():
    net = Mininet(topo=None, build=False, controller=None,
                  switch=OVSKernelSwitch, link=TCLink, autoSetMacs=False,
                  ipBase='172.16.0.0/16')

    info('*** Adding ONOS as a remote controller (%s:%d)\n' % (ONOS_IP, ONOS_PORT))
    c0 = net.addController('c0', controller=RemoteController,
                           ip=ONOS_IP, port=ONOS_PORT)

    info('*** Adding one OpenFlow 1.3 switch per room\n')
    switches = {}
    for i in RING:
        switches[i] = net.addSwitch('s%d' % i, cls=OVSKernelSwitch,
                                    protocols='OpenFlow13',
                                    dpid='%016x' % i)
        info('    s%d -> %s\n' % (i, SWITCH_ROOMS[i]))

    info('*** Adding PCs and servers (Class B /16)\n')
    for name, ip, mac, room, sw in HOSTS:
        host = net.addHost(name, ip=ip, mac=mac)
        net.addLink(host, switches[sw], bw=LINK_BW)
        info('    %-8s %-16s %s  (%s)\n' % (name, ip, mac, room))

    info('*** Building the ring between rooms\n')
    for a, b in zip(RING, RING[1:] + RING[:1]):
        net.addLink(switches[a], switches[b], bw=LINK_BW)
        info('    s%d <-> s%d\n' % (a, b))

    info('*** Starting network\n')
    net.build()
    c0.start()
    for sw in switches.values():
        sw.start([c0])

    info('\n*** Next steps (see the guide):\n'
         '    pingall                                   (run twice)\n'
         '    xterm h2 server2\n'
         '    server2: iperf -s -p 1171 -i 1\n'
         '    h2     : iperf -c 172.16.100.2 -p 1171 -t 120 -i 1\n'
         '    ONOS GUI: http://localhost:8181/onos/ui  (onos / rocks)\n\n')

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    campus()
