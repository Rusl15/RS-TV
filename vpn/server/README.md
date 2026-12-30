# Self-hosted WireGuard gateway

This folder will contain the reproducible VPS deployment for RS-VPN.

## Planned baseline
- Ubuntu 24.04 LTS VPS with a public IPv4 address (IPv6 optional).
- WireGuard via the distribution packages.
- UDP listener (default port 51820; configurable).
- IP forwarding and narrowly scoped NAT/firewall rules.
- One client keypair and one isolated tunnel address per device.
- SSH key authentication, unattended security updates, and no password-based root login.

## Required before deployment
Choose a VPS provider and country/region, create the VPS, and provide its public IP and SSH access method. Never send a private SSH key or WireGuard private key in chat or commit it to Git.

## TV routing
For Samsung Tizen, use a router that supports WireGuard client mode or a dedicated always-on gateway device. Configure policy-based routing so only the TV (or IPTV device) uses the tunnel if desired. Validate DNS, IPv4, IPv6, and kill-switch behaviour before relying on it.

No server is provisioned by this repository yet.
