"""Checks the numbers in the text of chapter 12."""
import ipaddress
import math

subnet = ipaddress.ip_network("10.20.4.0/26")
print("addresses in a /26:", subnet.num_addresses,
      "usable on AWS (5 reserved):", subnet.num_addresses - 5)

print("HPA: 4 pods at 90% CPU, target 60%:", math.ceil(4 * 90 / 60))
print("startup time allowed:", 5 * 24, "seconds")
print("liveness: restart after about", 10 * 6, "seconds")
print("rolling update, 4 pods, maxSurge 1, maxUnavailable 0: at most",
      4 + 1, "at least", 4)

share = 0.02
print("top 10, user may read 2% of documents, expected hits after a late"
      " filter:", 10 * share)
