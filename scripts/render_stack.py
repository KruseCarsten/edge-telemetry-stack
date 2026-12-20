import os
import yaml

with open("stack.yaml", "r", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

os.makedirs("compose", exist_ok=True)
os.makedirs("quadlet", exist_ok=True)

stack_name = cfg["stack_name"]
target_unit = f"{stack_name}.target"

# 1. Docker Compose generieren
compose = {
    "name": stack_name,
    "services": {},
    "volumes": {},
    "networks": {cfg["network"]: {"driver": "bridge"}},
}

for name, svc in cfg["services"].items():
    compose["services"][name] = {
        "image": svc["image"],
        "container_name": name,
        "restart": "unless-stopped",
        "ports": svc.get("ports", []),
        "volumes": svc.get("volumes", []),
        "command": svc.get("args", []),
        "networks": [cfg["network"]],
        "mem_limit": svc.get("memory_limit", "128M"),
    }
    for vol in svc.get("volumes", []):
        vol_name = vol.split(":")[0]
        compose["volumes"][vol_name] = {}

with open("compose/docker-compose.yml", "w", encoding="utf-8") as f:
    f.write("# AUTO-GENERATED FROM stack.yaml - DO NOT EDIT MANUALLY\n")
    yaml.safe_dump(compose, f, sort_keys=False)

# 2. Podman Quadlets + zentrales Systemd-Target generieren
with open(f"quadlet/{target_unit}", "w", encoding="utf-8") as f:
    f.write(
        "\n".join([
            "# AUTO-GENERATED FROM stack.yaml - DO NOT EDIT MANUALLY",
            "[Unit]",
            f"Description=Target for {stack_name} stack",
            "After=network-online.target",
            "Wants=network-online.target",
            "",
            "[Install]",
            "WantedBy=multi-user.target default.target",
        ])
        + "\n"
    )

with open(f"quadlet/{cfg['network']}.network", "w", encoding="utf-8") as f:
    f.write(
        f"# AUTO-GENERATED FROM stack.yaml\n[Network]\nNetworkName={cfg['network']}\n"
    )

for name, svc in cfg["services"].items():
    lines = [
        "# AUTO-GENERATED FROM stack.yaml - DO NOT EDIT MANUALLY",
        "[Unit]",
        f"Description={name} ({stack_name})",
        "After=network-online.target",
        f"PartOf={target_unit}",
        "",
        "[Container]",
        f"Image={svc['image']}",
        f"ContainerName={name}",
        f"Network={cfg['network']}.network",
        "AutoUpdate=registry",
    ]
    for port in svc.get("ports", []):
        lines.append(f"PublishPort={port}")
    for vol in svc.get("volumes", []):
        vol_name, mount_path = vol.split(":", 1)
        lines.append(f"Volume={vol_name}.volume:{mount_path}")
        with open(f"quadlet/{vol_name}.volume", "w", encoding="utf-8") as vf:
            vf.write("# AUTO-GENERATED FROM stack.yaml\n[Volume]\n")
    if svc.get("args"):
        lines.append(f"Exec={' '.join(svc['args'])}")

    lines.extend([
        "",
        "[Service]",
        "Restart=always",
        f"MemoryMax={svc.get('memory_limit', '128M')}",
        "",
        "[Install]",
        f"WantedBy={target_unit}",
    ])

    with open(f"quadlet/{name}.container", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

print("Compose, Quadlet & Target files generated successfully.")
