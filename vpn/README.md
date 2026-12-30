# RS-VPN

Private, self-hosted VPN for lawful IPTV connectivity.

## Goals
- Android app: connect/disconnect, import a WireGuard profile, show tunnel status.
- Self-hosted WireGuard gateways on VPS instances in user-selected countries.
- TV support through a WireGuard-capable router or a dedicated gateway device. Samsung Tizen TVs do not run the Android VPN app directly.
- Later: server inventory, health checks, split tunnelling, kill switch, and managed profile delivery.

## Architecture
1. Android client uses Android's VPNService API through the official WireGuard tunnel implementation.
2. Each VPS runs WireGuard. The server private key stays on the server; client private keys stay on their devices.
3. A router/gateway routes the TV or IPTV device through the chosen tunnel. Do not expose private keys in the M3U playlist, Git repository, app logs, or screenshots.
4. An optional management API can later provision devices and distribute client profiles over authenticated HTTPS. It must not be required for the initial client MVP.

## MVP milestones
1. Android project and build pipeline.
2. Secure WireGuard profile import and local encrypted storage.
3. Connect/disconnect and tunnel state.
4. VPS deployment guide and hardened server configuration.
5. Router/TV gateway instructions and DNS/leak testing.
6. Optional multi-country server management.

## Important constraints
- This repository currently hosts RS-TV playlist and EPG assets. RS-VPN is isolated under vpn/ and does not modify those assets.
- No VPN server is deployed yet. A VPS provider/account, region, and server access are required before a live tunnel can be tested.
- VPN cannot grant rights to content or bypass a provider's contractual/geographic restrictions. Use it only where access is authorized.
- A VPN cannot be embedded into an M3U file itself. TV traffic must go through a VPN-capable router/gateway, or a supported VPN app on the playback device.

## Security
Never commit WireGuard config files containing private keys, API tokens, passwords, or server credentials. Use placeholders in documentation and GitHub Actions secrets only for CI credentials.
