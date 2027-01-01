import ipaddress


def parse_network(text: str):
    """A network from "10.0.0.0/8"; a bare address becomes a single-host network."""
    return ipaddress.ip_network(text.strip(), strict=False)


def contains(network, address: str) -> bool:
    ip = ipaddress.ip_address(address.strip())
    if ip.version != network.version:
        return False
    return ip in network


def best_match(networks, address: str):
    """The most specific network that contains the address, or None."""
    ip = ipaddress.ip_address(address.strip())
    candidates = [n for n in networks if n.version == ip.version and ip in n]
    if not candidates:
        return None
    return max(candidates, key=lambda n: n.prefixlen)
