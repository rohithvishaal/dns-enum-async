# Async DNS Enumerator

A very simple high-performance, asynchronous DNS subdomain enumeration tool written in Python. This tool utilizes a worker-pool pattern to efficiently process large wordlists without overwhelming system resources or the target DNS server.

## Features

* **Asynchronous I/O**: Built on `aiodns` and `asyncio` for high-concurrency network operations.
* **Worker Pool Pattern**: Efficiently manages a set number of concurrent tasks, keeping memory usage flat regardless of wordlist size.
* **Real-time Feedback**: Prints successful hits immediately while maintaining a live progress bar.
* **Automated Output**: Saves all discovered records to a text file for further analysis.

## Installation

1. **Clone the repository**
   ```bash
   git clone [https://github.com/rohithvishaal/dns-enum-async.git](https://github.com/rohithvishaal/dns-enum-async.git)
   cd dns-enum-async
   ```

2. **Install**
   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Usage**
   ```
   python3 dns_enum_async.py [-h] domain file server <domain> <wordlist> <dns_server> [-c CONCURRENCY] [-t TIMEOUT] [-o OUTPUT]
   positional arguments:
    domain                The base domain (e.g., inlanefreight.htb)
    file                  Path to subdomains wordlist
    server                DNS Server IP

    options:
    -h, --help            show this help message and exit
    -c, --concurrency CONCURRENCY
                            Number of concurrent workers default: 100
    -t, --timeout TIMEOUT
                            Query timeout | default 2.0
    -o, --output OUTPUT   Output file | default subdomains.txt

   ```

4. **Usage Example**
```
python3 dns_enum_async.py dev.inlanefreight.htb ~/Downloads/SecLists/Discovery/DNS/fierce-hostlist.txt 10.129.29.97
[*] Loaded 2280 subdomains.
[*] DNS Server: 10.129.29.97 | Workers: 100
[+] Found: dev1.dev.inlanefreight.htb has address 10.12.3.6
[+] Found: ns.dev.inlanefreight.htb has address 127.0.0.1
[+] Found: win2k.dev.inlanefreight.htb has address 10.12.3.203
Scanning: 100%|███████████████████████████████████████████████████████████████████████████████████████████| 2280/2280 [00:06<00:00, 369.82query/s]
```
