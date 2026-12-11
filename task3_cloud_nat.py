#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - Coursework TASK 3
Student ID : 25104280

Cloud access emulation (Figure 3 of the brief):

   h1 --+
        s1 ---- s2 ---- s3 ---- nat0 ====> VM uplink ====> Internet / render.com
   h2 --+

Three Open vSwitch switches (standalone learning switches), two hosts, and a
Mininet NAT node attached to s3. The NAT node runs in the root namespace,
masquerades 10.0.0.0/24 behind the VM's own internet interface and is the
default gateway (10.0.0.254) of both hosts.

Run:   sudo python3 task3_cloud_nat.py
Then in the Mininet CLI:  xterm h1
Clean: sudo mn -c
"""

from mininet.net import Mininet
from mininet.node import OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info

GATEWAY = '10.0.0.254'
SITE_URL = 'https://wmcn-25104280.onrender.com'   # change to YOUR Render URL


def cloud():
    net = Mininet(topo=None, build=False, controller=None,
                  switch=OVSKernelSwitch, ipBase='10.0.0.0/24')

    info('*** Adding 3 switches (standalone = MAC-learning, no controller)\n')
    s1 = net.addSwitch('s1', failMode='standalone')
    s2 = net.addSwitch('s2', failMode='standalone')
    s3 = net.addSwitch('s3', failMode='standalone')

    info('*** Adding 2 hosts with the NAT node as default gateway\n')
    h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01',
                     defaultRoute='via ' + GATEWAY)
    h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02',
                     defaultRoute='via ' + GATEWAY)

    info('*** Links: h1,h2 - s1 - s2 - s3\n')
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)

    info('*** Adding NAT to the internet on s3 (gateway %s)\n' % GATEWAY)
    nat0 = net.addNAT(name='nat0', connect=False, ip=GATEWAY + '/24')
    net.addLink(nat0, s3)

    info('*** Starting network\n')
    net.build()          # also runs NAT.config(): ip_forward + iptables MASQUERADE
    net.start()

    info('\n*** Hosts can now reach the internet through nat0.\n'
         '*** In the Mininet CLI type:  xterm h1   and inside it run:\n'
         '    ip route\n'
         '    echo "nameserver 8.8.8.8" > /etc/resolv.conf\n'
         '    ping -c 4 8.8.8.8\n'
         '    ping -c 4 google.com\n'
         '    curl %s\n'
         '    w3m %s     (or: lynx %s)\n\n' % (SITE_URL, SITE_URL, SITE_URL))

    CLI(net)
    net.stop()           # removes the NAT iptables rules


if __name__ == '__main__':
    setLogLevel('info')
    cloud()
