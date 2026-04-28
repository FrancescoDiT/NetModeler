import sys
import os
import yaml
import ipaddress

USAGE = """usage: emulation.py [-h] [-d] definition
 
A tool to define the emulation of a network.
 
positional arguments:
   definition    the definition file of the network in YAML
 
options:
   -h, --help    show this help message and exit
   -d, --draw    output a map of the routers in GraphViz format"""

CWD = os.getcwd()

def load_data(filename):
    with open(filename, 'r') as file:
        return yaml.safe_load(file)

def parse_data(filename):
    data = load_data(filename)
    all_nodes = {**data.get('routers', {}), **data.get('hosts', {})}
    all_routers = list(data.get('routers', {}).keys())

    topology = {"routers": all_routers, "nodes": all_nodes, "subnets": {}}

    for node_name, interfaces in all_nodes.items():
        for intf_name, config in interfaces.items():

            iface = ipaddress.ip_interface(f"{config['address']}/{config['mask']}")
            subnet_key = str(iface.network)

            if subnet_key not in topology["subnets"]:
                topology["subnets"][subnet_key] = []

            topology["subnets"][subnet_key].append({
                "node": node_name,
                "intf": intf_name,
                "ip": config['address'],
                "cost": config.get('cost', 1)
            })

    return topology

def draw(filename):
    topology = parse_data(filename)
    dot = "graph Network {\n"
    dot += "    node [shape=circle];\n\n"

    for r in topology['routers']:
        dot += f'    "{r}";\n'

    dot += "\n"

    for subnet, members in topology['subnets'].items():

        router_members = [m for m in members if m['node'] in topology['routers']]

        if len(router_members) == 2:
            r1 = router_members[0]['node']
            r2 = router_members[1]['node']
            cost = router_members[0]['cost']
            dot += f'    "{r1}" -- "{r2}" [label="{cost}"];\n'

        elif len(router_members) > 2:
            net_id = subnet.replace('.', '_').replace('/', '_')
            dot += f'    "net_{net_id}" [shape=point, label=""];\n'
            for r_m in router_members:
                dot += f'    "{r_m["node"]}" -- "net_{net_id}" [label="{r_m["cost"]}"];\n'

    dot += "}"
    return dot




def simulate(filename):
    data = load_data(filename)
    print(data)

def main(argv):

    if len(argv) == 2 and argv[1].endswith('.yaml'):
        simulate(argv[1])
    elif len(argv) == 3 :
        if argv[1] == '-h' or argv[1] == '--help':
            print(USAGE)
            return
        if argv[1] == '-d' or argv[1] == '--draw' and argv[2].endswith('.yaml') and os.path.isfile(argv[2]):
            print(draw(argv[2]))
            return
    else:
        print(USAGE)
        return



if __name__ == '__main__':
    main(sys.argv)

