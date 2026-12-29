# Computer Networks — OSI vs TCP/IP & Subnetting
Semester 5 | Notezy Study Notes

## 1. OSI 7 Layers
7. Application (HTTP, DNS, SMTP, FTP)
6. Presentation (Encryption, Compression)
5. Session (Dialog Control)
4. Transport (TCP, UDP)
3. Network (IP, ICMP, Routing)
2. Data Link (MAC, Ethernet, Switching)
1. Physical (Bits, Cables, Signals)

## 2. TCP vs UDP
- TCP: Connection-oriented, reliable, ordered, flow & congestion control.
- UDP: Connectionless, lightweight, fast (used in streaming, DNS, gaming).

## 3. TCP Three-Way Handshake
Client -> SYN -> Server
Server -> SYN-ACK -> Client
Client -> ACK -> Server

## 4. Subnetting Quick Formula
- Number of subnets = 2^s (borrowed bits)
- Usable hosts per subnet = 2^h - 2 (remaining host bits minus network & broadcast)
