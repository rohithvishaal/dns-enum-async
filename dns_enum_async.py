import asyncio
import aiodns
import argparse
import sys
from tqdm import tqdm


async def worker(queue, resolver, domain, pbar, out_file):
    """
    Worker that consumes subdomains and extracts IPs from the .answer attribute.
    """
    while True:
        sub = await queue.get()
        if sub is None:
            queue.task_done()
            break

        target = f"{sub}.{domain}"
        try:
            # Querying for 'A' records using the newer query_dns method
            result = await resolver.query_dns(target, 'A')

            # The records are contained within the 'answer' attribute of the result
            if hasattr(result, 'answer'):
                for record in result.answer:
                    # Accessing the IP via record.data.addr as per aiodns docs
                    if hasattr(record, 'data') and hasattr(record.data, 'addr'):
                        ip_addr = record.data.addr
                        output = f"{target} has address {ip_addr}"

                        tqdm.write(f"[+] Found: {output}")
                        out_file.write(output + "\n")
                        out_file.flush()
        except (aiodns.error.DNSError):
            # NXDOMAIN or No Answer - perfectly normal during enumeration
            pass
        except Exception as e:
            tqdm.write(f"[!] Error on {target}: {e}")
        finally:
            pbar.update(1)
            queue.task_done()


async def main():
    parser = argparse.ArgumentParser(
        description="Professional Async DNS Enumerator")
    parser.add_argument(
        "domain", help="The base domain (e.g., inlanefreight.htb)")
    parser.add_argument("file", help="Path to subdomains wordlist")
    parser.add_argument("server", help="DNS Server IP")
    parser.add_argument("-c", "--concurrency", type=int,
                        default=100, help="Number of concurrent workers")
    parser.add_argument("-t", "--timeout", type=float,
                        default=2.0, help="Query timeout")
    parser.add_argument(
        "-o", "--output", default="subdomains.txt", help="Output file")

    args = parser.parse_args()

    resolver = aiodns.DNSResolver(
        nameservers=[args.server], timeout=args.timeout)

    try:
        with open(args.file, 'r') as f:
            subdomains = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"[-] Error: Wordlist '{args.file}' not found.")
        sys.exit(1)

    queue = asyncio.Queue()
    for sub in subdomains:
        queue.put_nowait(sub)

    # Sentinel values to close workers
    for _ in range(args.concurrency):
        queue.put_nowait(None)

    print(f"[*] Loaded {len(subdomains)} subdomains.")
    print(f"[*] DNS Server: {args.server} | Workers: {args.concurrency}")

    with open(args.output, 'w') as out_file:
        with tqdm(total=len(subdomains), unit="query", desc="Scanning") as pbar:
            workers = [
                asyncio.create_task(
                    worker(queue, resolver, args.domain, pbar, out_file))
                for _ in range(args.concurrency)
            ]
            await asyncio.gather(*workers)

    print(f"\n[*] Finished. Results saved to {args.output}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[!] Interrupted by user. Exiting...")
        sys.exit(0)
