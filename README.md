![Github stars](https://badgen.net/github/stars/KruseCarsten/edge-telemetry-stack?icon=github&label=stars)
![Github forks](https://badgen.net/github/forks/KruseCarsten/edge-telemetry-stack?icon=github&label=forks)
![Github issues](https://img.shields.io/github/issues/KruseCarsten/edge-telemetry-stack)
![Github last-commit](https://img.shields.io/github/last-commit/KruseCarsten/edge-telemetry-stack)

# Edge Telemetry Stack

A lightweight, resource-efficient time-series and logging stack designed for industrial edge controllers (e.g., Linux-based PLCs on `arm32`/`armv7`, `arm64`, and `amd64`), IIoT gateways, and home servers.

Built around **[VictoriaMetrics](https://victoriametrics.com)** and **[VictoriaLogs](https://victoriametrics.com)**, this repository uses a **Single Source of Truth (`stack.yaml`)** approach: all deployment manifests for **Docker Compose** and **Podman Quadlets (systemd)** are automatically rendered, syntax-checked, and integration-tested via GitHub Actions.

## 🎯 Key Features

* **True Multi-Architecture Support:** Runs natively on `linux/arm/v7` (`arm32`), `linux/arm64`, and `linux/amd64` using official upstream images.
* **Edge-Optimized Footprint:** Tuned memory limits (`-memory.allowedPercent=30`) and high data compression to protect flash storage (eMMC / SD cards) on embedded devices.
* **Single Source of Truth:** Edit `stack.yaml` once—GitHub Actions automatically renders and validates `compose/docker-compose.yml` and `quadlet/*` upon merge to `main`.
* **Automated CI/CD & Health Checks:** Every Pull Request and weekly schedule verifies Podman Quadlet systemd unit generation and runs live ingestion tests.

## 📦 Included Services

| Service | Purpose | Default Port | Protocol / API |
| :--- | :--- | :--- | :--- |
| **VictoriaMetrics** | High-frequency numerical time-series (RMS values, setpoints, process data) | `8428` | InfluxDB Line Protocol, Prometheus Remote Write, HTTP/JSON |
| **VictoriaLogs** | Structured event and controller logs (`syslog-ng`, state transitions, alarms) | `9428` | JSON Line, Syslog / HTTP ingestion |

## 🚀 Quick Start

### Option A: Docker Compose / Podman Compose

```bash
git clone https://github.com
cd edge-telemetry-stack
docker compose -f compose/docker-compose.yml up -d
```

### Option B: Podman Quadlets (Systemd Integration)

Copy the generated Quadlet unit files to your systemd container directory and reload the daemon:

```bash
sudo cp quadlet/* /etc/containers/systemd/
sudo systemctl daemon-reload
sudo systemctl enable --now edge-telemetry.target
```

## 🛠️ Customizing the Stack

1. Fork or clone this repository.
2. Adjust ports, retention periods, or memory limits in **`stack.yaml`**.
3. Open a Pull Request (which automatically validates and tests your changes) or run the renderer locally:
   ```bash
   pip install pyyaml
   python3 scripts/render_stack.py
   ```

## 📄 License

The configuration templates, generator scripts, and CI workflows in this repository are licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.  
Third-party container images (`VictoriaMetrics` and `VictoriaLogs`) are subject to their respective upstream licenses (**Apache License 2.0**).
