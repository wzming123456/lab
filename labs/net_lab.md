# Workshop 2-3 网络排查

Run each command, then answer the question under it in your notes. Use only public test sites and your own relay.

## 1. DNS

```bash
dig example.com +short
dig example.com AAAA +short
dig example.com +trace | tail -5
```

- Which IPv4 address did you get? Is it in a private range?
- What does `+trace` show about who answers a name?

## 2. TCP and HTTP

```bash
python -m relay.server &          # in the lab folder, after Workshop 3-1; or skip this part on Day 2
nc -vz 127.0.0.1 8080
curl -v http://127.0.0.1:8080/healthz
curl -s -o /dev/null -w "%{http_code} %{time_total}s\n" https://example.com
```

- What does a refused connection look like, compared with a timeout? Try `nc -vz -w 3 10.255.255.1 80`.
- Which status code tells you "the server is up but not healthy"?

## 3. TLS

```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

- When does the certificate expire? Who issued it?
- What would `curl` say about a self-signed certificate, and why must you not "fix" it with `-k` in production scripts?

## 4. Listening ports on your machine

```bash
ss -ltnp 2>/dev/null || lsof -iTCP -sTCP:LISTEN
```

- Which processes listen on 0.0.0.0, and which only on 127.0.0.1? Which is safer for a lab service, and why?

## 5. CIDR

Work these out by hand, then check with `python -c "import ipaddress; print(ipaddress.ip_network('172.16.1.0/24').num_addresses)"`.

| CIDR | How many addresses | First | Last |
| --- | --- | --- | --- |
| 172.16.1.0/24 | | | |
| 172.16.0.0/12 | | | |
| 172.16.5.10/32 | | | |
| 0.0.0.0/0 | | | |

## 6. Firewall review

Open `labs/firewall_rules.csv`. Subnets: internal load balancer 172.16.1.0/24, app hosts 172.16.2.0/24, database 172.16.3.0/24, monitoring host 172.16.5.10.
For each rule write KEEP, CHANGE or REMOVE, and one line of reason. The design you are aiming for:

- No host is reachable from the internet except the public load balancer on 443 and the VPN router.
- People reach hosts through the VPN and a session manager, not public SSH or remote desktop.
- The database accepts connections only from the app hosts' subnet.
