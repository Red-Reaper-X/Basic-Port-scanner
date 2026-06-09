

import socket
import concurrent.futures  # For multi-threading
import json               # For exporting results

def scan_port(target, port, timeout=1):
    """Scan a single port on the target."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            result = s.connect_ex((target, port))
            if result == 0:
                # Banner grabbing (optional)
                try:
                    banner = s.recv(1024).decode().strip()
                except:
                    banner = "Unknown"
                return port, "OPEN", banner
    except Exception as e:
        pass
    return port, "CLOSED", None

def scan_target(target, start_port, end_port, max_threads=100):
    """Scan a range of ports on the target."""
    open_ports = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_threads) as executor:
        futures = [executor.submit(scan_port, target, port) for port in range(start_port, end_port + 1)]
        for future in concurrent.futures.as_completed(futures):
            port, status, banner = future.result()
            if status == "OPEN":
                open_ports.append((port, status, banner))
                print(f"[+] Port {port} is {status} (Banner: {banner})")
    return open_ports

def export_results(target, open_ports, filename="scan_results.json"):
    """Export scan results to a JSON file."""
    results = {
        "target": target,
        "open_ports": [{"port": port, "status": status, "banner": banner} for port, status, banner in open_ports]
    }
    with open(filename, "w") as f:
        json.dump(results, f, indent=4)
    print(f"\nScan results exported to {filename}")

def main():
    target = input("Enter target (e.g., scanme.nmap.org): ")
    start_port = int(input("Enter start port: "))
    end_port = int(input("Enter end port: "))

    print(f"\nScanning Target: {target}")
    print("----------------------------------------")

    open_ports = scan_target(target, start_port, end_port)

    print("\nScan Completed.")
    export = input("Export results to file? (y/n): ").lower()
    if export == "y":
        export_results(target, open_ports)

if __name__ == "__main__":
    main()
