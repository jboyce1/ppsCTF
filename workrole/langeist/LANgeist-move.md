---
layout: move
title: LANgeist
---

<p><strong>MOVE edition.</strong> <a href="{{ '/workrole/langeist/LANgeist' | relative_url }}">Open the original lesson</a>.</p>

# LANgeist

Capture packets on Kali, then move the capture to Ubuntu and read its traffic from Kali.

<div style="text-align: center;">
  <img src="{{ 'workrole/langeist/images/GhostofLAN.png' | relative_url }}" alt="LANgeist" style="max-width: 80%; height: auto;">
</div>

<details class="move-help" markdown="1">
<summary>Role background and optional programs</summary>

## You can talk about us...
### `but you can't talk without us`
---

**play a game while I yap:**

```bash
sudo apt install nsnake
```

```bash
nsnake
```

```bash
sudo apt install moon-buggy
```

```bash
moon-buggy
```

```bash
sudo apt install bsdgames
```

```bash
man atc
```

```bash
atc
```

**Specific Skills:**
- Use TCP dump to identify traffic, gather detailed information about each packet sent
- Use TCP dump to gather the entire packet, to include the packet payload
- Use TCP dump to isolate attackers on your network with known IP addresses
- Use SSH and Wireshark to remotely capture network traffic
- Use Wireshark to capture traffic in promiscuous mode
- Use the Dsniff tool Macof to conduct a MAC Flood attack

### **Offensive Operations:**
In the context of offensive cyber operations, tools like TCPdump, Wireshark, and Dsniff are integral to the toolkit of a skilled attacker or Red Team member. These tools serve multiple purposes, from reconnaissance to active network disruption.

**Reconnaissance and Data Exfiltration:**
TCPdump is a powerful command-line packet analyzer that allows for the capture of packets flowing through a network. In an offensive scenario, an attacker could use TCPdump to monitor and analyze traffic in real-time, identifying patterns, vulnerabilities, or valuable data. For instance, capturing packets to and from a target server could reveal unencrypted credentials, session tokens, or proprietary information being transmitted over the network. By gathering detailed packet payloads, attackers can reconstruct user sessions or exfiltrate sensitive data undetected. In a team vs team scenerio, knowing what the defenders are doing is going to help you know where you to attack.

**Man-in-the-Middle (MitM) and Network Disruption:**
Further exploiting network vulnerabilities, an attacker could employ the Dsniff tool suite, specifically the Macof tool, to conduct a MAC Flood attack. This type of attack overwhelms a switch's MAC address table, causing it to behave like a hub and broadcast packets to all ports. In this compromised state, an attacker can use TCPdump or Wireshark to capture a broad swath of network traffic, intercepting sensitive information that would normally not be accessible. This approach not only aids in information gathering but also disrupts normal network operations, potentially masking other malicious activities or creating a diversion. At the higher levels of point scale, you will have to get past a switch to get into the other teams network. This may not be in the 2024 session so do not spend cycles on it unless explicitly told.

**Remote Traffic Capture:**
Combining SSH with Wireshark provides an attacker the ability to remotely capture network traffic in a stealthy manner. By establishing an SSH tunnel to a compromised host within the target network, attackers can remotely execute Wireshark or TCPdump, funneling captured traffic back through the tunnel for analysis. This method allows for the monitoring of network traffic without being physically present on the network, reducing the risk of detection. This is going to be critical to get into the other teams network to see how their defenders are trying to protect their computers.

### **Defensive Operations:**
On the flip side, the same tools can be invaluable for defensive cyber operations, aiding Blue Team members in monitoring, diagnosing, and responding to threats.

**Network Monitoring and Anomaly Detection:**
TCPdump and Wireshark are essential for Blue Teams for continuous network monitoring. By capturing and analyzing traffic, defenders can spot unusual patterns that may indicate a breach, such as unexpected data flows or communications with known malicious IP addresses. For instance, using TCPdump to isolate traffic from or to known malicious actors can help in quickly identifying compromised systems. TCPdump is going to be the best way to see if someone from the other team is lurking or acting on your network.

**Incident Response and Forensics:**
During an incident, detailed packet captures are invaluable. They allow defenders to reconstruct the actions of an attacker, understand the scope of a breach, and identify exactly what data may have been compromised or exfiltrated. Capturing payloads enables a detailed forensic analysis, which is crucial for understanding the attack vector, the extent of the damage, and for preventing future breaches. This is will help you identify what the attackers are looking for to know if you need to stop them, kick them off, or let them waste time.

**Ensuring Network Resilience:**
From a defensive perspective, understanding and simulating attack techniques like MAC Flood attacks enables teams to reinforce their networks against such threats. By testing their own networks with tools like Dsniff, defenders can identify vulnerabilities in their infrastructure and apply necessary mitigations, such as improving switch security settings or implementing intrusion detection systems that can alert on such attack patterns. By practicing the offense, you will see what configurations need to be made (or unmade) to prevent the attacks. The network starts as vulnerable and you patch holes as you go.

**Secure Configuration and Encryption:**
The use of SSH for secure communication exemplifies best practices in encryption and secure configuration management. Encouraging the use of encrypted protocols for remote administration and data transfer can significantly reduce the risk of credential interception and unauthorized access. This is hard to get around as your students and staff will need to be able to log in and you cannot choose multifactor authentication for students or expect them to have RSA tokens on their devices.

</details>

# Part 1 · Save a tcpdump text file

<section class="move-card" aria-label="Part 1 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Create localtcpdump.txt on your Kali desktop.</dd>
<dt><span>O</span> Objective</dt><dd>Capture ten packets and save their summaries as text.</dd>
<dt><span>V</span> Validation</dt><dd>Open localtcpdump.txt on the desktop and show the packet lines.</dd>
<dt><span>E</span> Explain / Expand</dt><dd>How did you create the file? Pick a line. What could its timestamp, addresses, or ports help you find out?</dd>
</dl>
</section>

## Tools and downloads

tcpdump

<details class="move-help" markdown="1">
<summary>Part 1 walkthrough</summary>

## TCP Dump
### A Data-network packet analyzer program that runs inside the Terminal

**Step 1) Find your internet connection**

Run this on Kali. The examples below use `eth0`. If your range interface has another name, substitute it.

```bash
tcpdump -D
```

 <div style="text-align: center;">
  <img src="{{ 'workrole/langeist/images/tcpdump--D.png' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>

**Step 2) Run the packet capture**

```bash
sudo tcpdump -i eth0
```

Press Ctrl+C to stop the capture.

<div style="text-align: center;">
  <img src="{{ 'workrole/langeist/images/tcpdump-packet-description.png' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>

**Step 3) Dig a bit deeper into TCP dump (v stands for verbose)**

```bash
sudo tcpdump -i eth0 -c 10 -v
```

```bash
sudo tcpdump -i eth0 -c 100 -v | grep "tcp 8949"
```

**Step 4) To get un-human readable, such as we will use later, see what looks like (capturing the whole packet)**

```bash
sudo tcpdump -s 0 -U -n -w - -i eth0
```

This writes binary capture data to the terminal. Press Ctrl+C before the next step.

**Step 5) Print the output to a text file**
From your home directory, navigate to the Desktop:

```bash
cd Desktop
```

Now, capture the packets as a txt file use the > redirection tool:

```bash
sudo tcpdump -c 10 -q > localtcpdump.txt
```

is redirecting the output from the screen to a file named localtcpdump.txt

To read the file, use the following command:

```bash
cat localtcpdump.txt
```

or try

```bash
tail localtcpdump.txt
```

for just the most recently collected

### Try it now:
Create a localtcpdump.txt file on your desktop
Open the file and read its contents

### Explanation of flags in step 3 of TCP Dump
**Skip this if you're not curious- it is just information and less relevant**

**1**: This is the packet number in the sequence of captured packets.

**16:27:02.202246**: The timestamp when the packet was captured, given in hours, minutes, seconds, and microseconds.

**IP**: Indicates that this is an IP packet.

**tos 0x0**: The Type of Service (ToS) field (now known as the Differentiated Services Field, DSCP), here showing a value of 0, indicating default precedence.

**ttl 64**: Time To Live, the remaining hops before the packet is discarded. Here, it's set to 64.

**id 45646**: Identification number of the IP packet. This is used to help piece together data fragments.

**offset 0**: The fragment offset in the packet. An offset of 0 indicates this is the first (or only) fragment.

**flags [DF]**: Flags set on the packet. DF stands for "Don't Fragment," indicating that this packet should not be fragmented.

**proto TCP (6)**: The protocol used, TCP, with a protocol number of 6.

**length 89**: The total length of the IP packet, including headers and data, in bytes.

**10.15.128.194.38886 > 10.15.23.143.5901**: Source and destination IP addresses and ports. The packet is from IP 10.15.128.194, port 38886, to IP 10.15.23.143, port 5901.

**Flags [P.]**: TCP flags. P stands for PSH (Push Function), indicating the sender wants the receiving application to be prompted to read this data immediately. The dot represents the ACK flag, acknowledging receipt of a packet.

**cksum 0x1dde (correct)**: The checksum of the TCP segment, which is used to detect data corruption in the header and payload. "Correct" indicates the checksum is valid.

**seq 1829878155:1829878192**: The sequence number of the first byte in this packet and the sequence number the next packet will start with, indicating the order of the packets.

**ack 1760819870**: The acknowledgment number, indicating the next sequence number expected from the other side, confirming receipt of packets up to this number.

**win 3983**: The window size, indicating how many bytes of data the sender of this packet is willing to receive (TCP flow control).

**options [nop,nop,TS val 1036420066 ecr 270331338]**: TCP options present in this packet. "nop" stands for "No Operation" and is used for alignment. "TS val" and "ecr" are related to TCP timestamps for RTT measurement and PAWS (Protection Against Wrapped Sequence numbers). The value after "TS val" is the timestamp, and "ecr" is the echo reply of the timestamp.

**length 37**: The length of the TCP payload, in bytes. This does not include the IP or TCP header sizes.

<div style="text-align: center;">
<iframe width="560" height="315" src="https://www.youtube.com/embed/j3yEfOxOHTU?si=eeobo7EP1nzXN8df" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>

</details>

# Part 2 · Watch a ping flood in iftop

<section class="move-card" aria-label="Part 2 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Send a short ping flood from Ubuntu to your Kali host and capture the change in iftop.</dd>
<dt><span>O</span> Objective</dt><dd>Use reverse grep to hide SSH and domain traffic, then watch the Ubuntu–Kali connection.</dd>
<dt><span>V</span> Validation</dt><dd>Capture the iftop view on Kali while the Ubuntu traffic is visible.</dd>
<dt><span>E</span> Explain / Expand</dt><dd>Which lines did reverse grep remove? How did you recognize the sender in iftop?</dd>
</dl>
</section>

## Tools and downloads

```bash
sudo apt install -y iftop
```

<details class="move-help" markdown="1">
<summary>Part 2 walkthrough</summary>

### Find both addresses

Run this on Kali and again on Ubuntu. Find each VM’s range address and the interface beside it. The examples below use `eth0` on Kali. Substitute your interface if it differs.

```bash
ip addr
```

On Kali, start iftop. Press **n** if you want to see the endpoints as IP addresses. Leave iftop running and open a second Kali terminal for tcpdump.

```bash
sudo iftop -i eth0
```

### Narrow down the traffic

Start with short, numbered packet summaries. Press Ctrl+C between captures.

```bash
sudo tcpdump -i eth0 -q --number
```

Keep lines containing a range address beginning with `10.15.`. The backslashes make grep match literal dots. The `-l` option makes tcpdump send each line through the pipe as it prints.

```bash
sudo tcpdump -l -i eth0 -q --number | grep '10\.15\.'
```

Reverse the search to hide lines containing `ssh` or `domain`. The two forms below select the same lines.

```bash
sudo tcpdump -l -i eth0 | grep -v ssh | grep -v domain
```

```bash
sudo tcpdump -l -i eth0 | grep -Ev "ssh|domain"
```

To exclude one more address, add it to the pattern. The example excludes `10.15.171.53`.

```bash
sudo tcpdump -l -i eth0 | grep -Ev 'ssh|domain|10\.15\.171\.53'
```

<div style="text-align: center;">
  <img src="{{ 'workrole/langeist/images/Use--q-and---number-to-make-it-more-human-readable.png' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>

### Watch from Kali

Leave a reverse grep running. On Ubuntu, replace `KALI_IP` with your Kali address. Send a few pings and find Ubuntu’s address in the filtered tcpdump output on Kali.

```bash
ping -c 3 KALI_IP
```

Bring iftop to the front on Kali. From Ubuntu, run this short flood-mode sample against the same Kali address. It sends 50 ordinary echo requests, spaced 0.2 seconds apart, and stops on its own.

```bash
sudo ping -f -i 0.2 -c 50 KALI_IP
```

Capture the iftop view while the requests are arriving. Look for the rate on the line from Ubuntu to Kali, then watch what happens to that rate after the requests stop.

<div style="text-align: center;">
<iframe width="560" height="315" src="https://www.youtube.com/embed/Q55KTQj5FGw?si=PQLeyg79d7GaNXHi" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>

</details>

# Part 3 · Read the Wireshark captures

<section class="move-card" aria-label="Part 3 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Find the password submitted over HTTP in simplehttp.pcap.</dd>
<dt><span>O</span> Objective</dt><dd>Read the HTTP request and describe what happens in the SSH capture.</dd>
<dt><span>V</span> Validation</dt><dd>Submit the password and the SSH capture description in the two response forms.</dd>
<dt><span>E</span> Explain / Expand</dt><dd>Which details can you read in each capture?</dd>
</dl>
</section>

## Tools and downloads

Wireshark and CyberChef. Download both captures on Kali.

```bash
wget https://github.com/jboyce1/ppsCTF/raw/main/workrole/langeist/challenges/simplehttp.pcap
```

```bash
wget https://github.com/jboyce1/ppsCTF/raw/main/workrole/langeist/challenges/SSH_10-15-17-162-to-10.15.2.-29.pcapng
```

<details class="move-help" markdown="1">
<summary>Part 3 walkthrough</summary>

### Capture a visit to Google

On Kali, enable promiscuous mode on the range interface. Use either command for `eth0`.

```bash
sudo ifconfig eth0 promisc
```

```bash
sudo ip link set eth0 promisc on
```

Check which interface line contains `PROMISC`.

```bash
ip a | grep "PROMISC"
```

Open Wireshark with sudo for this local capture. Double-click **eth0** to start.

```bash
sudo wireshark
```

In the Kali browser, go to Google and search for **what is my IP**. Read the public IP shown by an IP lookup result. Back in Wireshark, stop the capture and inspect an outbound packet from the visit. Compare its source address on Kali with the public address you saw in the browser.

To remove a display filter, click in the filter bar, press **Ctrl+A**, then **Backspace**, then **Enter**. An empty filter shows all packets in the capture.

### Find the HTTP submission

Choose **File → Open** and open `simplehttp.pcap` from the directory where you ran wget. Type `http.request` in the display filter bar and press **Enter**. Look for the request that submits the form. Expand **Hypertext Transfer Protocol** and inspect the request URI for the submitted value.

If the value contains percent escapes such as `%7B`, copy just the value. In the range browser, open CyberChef at `https://gchq.github.io/CyberChef/`. Paste it into **Input**, search **Operations** for **URL Decode**, and drag it into **Recipe**. Read **Output**. If Auto Bake is off, click **Bake**.

Submit what was sent in the form. [HTTP capture response](https://forms.office.com/Pages/ResponsePage.aspx?id=mhxxjxzsu023kLsMdxsdzM6J33C5yQRJgc1SHWy_64dUNTk4WlI5QjQyMVdPVlI5VUg0SlhWTzBMQy4u)

### Read the SSH capture

Delete the display filter and press **Enter**. Open `SSH_10-15-17-162-to-10.15.2.-29.pcapng`. Use the packet list to identify the endpoints and follow the exchange from the first packets to the last. Describe what you see. [SSH capture response](https://forms.office.com/Pages/ResponsePage.aspx?id=mhxxjxzsu023kLsMdxsdzM6J33C5yQRJgc1SHWy_64dURVlWV00xUEE0RFc4R01OVTA1RzZJTFUyQy4u)

<div style="text-align: center;">
<iframe width="560" height="315" src="https://www.youtube.com/embed/TYqdU9GPRDE?si=raK3NlXORXF6iOtP" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>

</details>

# Part 4a · Capture Ubuntu traffic through a FIFO

<section class="move-card" aria-label="Part 4a MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Identify who is getting pinged from the capture on Ubuntu.</dd>
<dt><span>O</span> Objective</dt><dd>Stream Ubuntu’s packets over SSH into a named pipe on Kali.</dd>
<dt><span>V</span> Validation</dt><dd>Watch the echo requests arrive live and identify their source and destination.</dd>
<dt><span>E</span> Explain / Expand</dt><dd>Which interface saw the requests? Why does that interface belong in the remote command?</dd>
</dl>
</section>

## Tools and downloads

Wireshark, tcpdump, SSH, and mkfifo.

<details class="move-help" markdown="1">
<summary>Part 4a walkthrough</summary>

### Identify the capture interface

Work in the main room with the instructor or use three boxes with your team. Kali displays the capture, Ubuntu supplies it, and the third box sends the pings. Use the same three boxes for both methods.

From Kali, log in to your assigned Ubuntu box. Throughout Part 4, replace the example address `10.15.174.55` with that box’s address.

```bash
ssh ubuntu@10.15.174.55
```

On Ubuntu, show the route. On the line beginning with `default`, look for the name after `dev`.

```bash
ip route
```

Match that name to the interface that holds Ubuntu’s range address.

```bash
ip -br addr
```

In the example, Ubuntu’s range address is on `ens5`. That is where tcpdump will see the pings. Kali’s local interface is `eth0`. Use the interface you found on Ubuntu in both remote capture commands. Return to Kali.

```bash
exit
```

### Kali terminal 1 · Start the reader

Create the capture directory.

```bash
mkdir -p ~/Desktop/rc/
```

On the first run, create the named pipe. On subsequent runs, reuse it.

```bash
mkfifo ~/Desktop/rc/capture_pipe
```

Check the first character of the listing. A `p` means this path is a pipe. A leading `-` means it is a regular file. If you find a regular file from a previous attempt, rename it on the desktop to keep the saved capture, then repeat the pipe creation step.

```bash
ls -l ~/Desktop/rc/capture_pipe
```

Start Wireshark as your Kali user. This time the capture source is the pipe. `-k` starts the capture and `-S` updates the packet list while the capture runs. Leave this window open.

```bash
wireshark -k -S -i ~/Desktop/rc/capture_pipe
```

If Kali reports that it cannot run its local capture helper, close that window and use the original lesson’s sudo launch with the same pipe.

```bash
sudo wireshark -k -S -i ~/Desktop/rc/capture_pipe
```

### Kali terminal 2 · Start the writer

Send the remote capture to the same pipe. Enter the Ubuntu SSH password if prompted.

```bash
ssh -T ubuntu@10.15.174.55 'sudo -n /usr/bin/tcpdump -s 0 -U -n -w - -i ens5 not port 22' > ~/Desktop/rc/capture_pipe
```

SSH’s `-T` keeps terminal formatting out of the packet stream. On Ubuntu, `-w -` writes capture bytes to stdout and `-U` flushes each packet. The filter `not port 22` leaves out the SSH connection carrying the capture.

### Third box · Make the traffic

Ping the assigned Ubuntu address from the third box.

```bash
ping -c 3 10.15.174.55
```

On Kali, enter `icmp` in Wireshark’s display filter and press **Enter**. Find an **Echo (ping) request**. Its **Source** is the sender and its **Destination** is the box being pinged. Repeat the three pings with Wireshark still open. The packet count should rise in the same window.

If packets appear only after reopening the pipe, stop and start the **terminal 1** command again. **File → Open** reads a saved capture. For a live view, use the pipe as the `-i` capture source. If terminal 2 waits before showing any SSH output, check that both commands use the same pipe and the reader is running.

When finished, press Ctrl+C in terminal 2 and stop the capture in Wireshark before Part 4b.

<details class="move-help" markdown="1">
<summary>Instructor setup if Ubuntu reports “sudo: a password is required”</summary>

Both methods run tcpdump on Ubuntu. If SSH login succeeds but remote sudo needs a password, check the executable path on Ubuntu.

```bash
command -v tcpdump
```

On the designated capture VM, the administrator can authorize the exact capture command. Match the account, executable path, interface, and arguments to the lab VM.

```bash
sudo visudo -f /etc/sudoers.d/sshdump
```

For the example host, the sudoers entry is `ubuntu ALL=(root) NOPASSWD: /usr/bin/tcpdump -s 0 -U -n -w - -i ens5 not port 22`.

</details>

<div style="text-align: center;">
<iframe width="560" height="315" src="https://www.youtube.com/embed/STaGzIRAZG8?si=6Iq3ddsSPJmtm5MV" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>

</details>

# Part 4b · Capture Ubuntu traffic with sshdump

<section class="move-card" aria-label="Part 4b MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Identify the ping sender and recipient using Wireshark’s SSH remote capture.</dd>
<dt><span>O</span> Objective</dt><dd>Run the remote tcpdump command from the sshdump Capture tab.</dd>
<dt><span>V</span> Validation</dt><dd>Find the third box’s echo requests in the sshdump capture on Kali.</dd>
<dt><span>E</span> Explain / Expand</dt><dd>Do both capture methods show the same sender and recipient?</dd>
</dl>
</section>

## Tools and downloads

Wireshark with SSH remote capture (sshdump), SSH, and tcpdump.

<details class="move-help" markdown="1">
<summary>Part 4b walkthrough</summary>

Use the same three boxes and the Ubuntu interface you checked in Part 4a. Open Wireshark as your normal user on Kali. The custom command supplies sudo on Ubuntu.

```bash
wireshark
```

1. Open **Capture → Options**. Click the gear beside **SSH remote capture: sshdump**.
2. Under **Server**, enter the assigned Ubuntu address (example `10.15.174.55`) and port `22`.
3. Under **Authentication**, enter the Ubuntu account and its lab SSH password.
4. Under **Capture → Remote capture command selection**, select **Other**. Paste the line below into **Remote capture command**. Leave **Gain capture privilege on the remote machine** set to **none**. The command already includes `sudo -n`.

```bash
sudo -n /usr/bin/tcpdump -s 0 -U -n -w - -i ens5 not port 22
```

Click **Start**. From the third box, send three pings to Ubuntu.

```bash
ping -c 3 10.15.174.55
```

In Wireshark on Kali, filter on `icmp`. Read the source and destination of an echo request and compare them with Part 4a. If SSH connects but tcpdump reports a capture permission error, reopen **Capture** and check that **Other** is selected. Typing into the command field alone leaves the built-in tcpdump option active.

<div style="text-align: center;">
<iframe width="560" height="315" src="https://www.youtube.com/embed/JWdGPClLBaw?si=Lti2olTado-CNXAu" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>

</details>

# Part 5 · Discuss an on-path capture

<section class="move-card" aria-label="Part 5 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Discuss the Ettercap example with the instructor. The exercise does not work on the CYBER.ORG range.</dd>
<dt><span>O</span> Objective</dt><dd>Trace the path between the SSH client, the observer, and the server.</dd>
<dt><span>V</span> Validation</dt><dd>Point out which two hosts are exchanging SSH traffic.</dd>
<dt><span>E</span> Explain / Expand</dt><dd>What could an observer learn from the packets while the SSH session is encrypted?</dd>
</dl>
</section>

<details class="move-help" markdown="1">
<summary>Part 5 discussion</summary>

In the original host list below, Kali1 (10.15.39.9) connects to Ubuntu (10.15.109.49) over SSH. Kali2 is the observer. If the packets pass through Kali2, which endpoint addresses, packet sizes, and timings can the observer see? What happens to the login text once SSH encryption is active?

<div style="text-align: center;">
  <img src="{{ 'workrole/langeist/images/ettercap7.png' | relative_url }}" alt="Ettercap host list with the Kali client and Ubuntu server addresses" style="max-width: 80%; height: auto;">
</div>

</details>

# Part 6 · Catch Me If You Can

<section class="move-card" aria-label="Part 6 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Start on the instructor’s Kali screen share and read the clue for the next box.</dd>
<dt><span>O</span> Objective</dt><dd>Isolate a conversation, follow its TCP stream, then read traffic from the next box through a FIFO.</dd>
<dt><span>V</span> Validation</dt><dd>Post the challenge usernames, passwords, and flags your group found at the end of the night.</dd>
<dt><span>E</span> Explain / Expand</dt><dd>Which conversation carried the clue? How could you tell which box it referred to?</dd>
</dl>
</section>

## Tools and downloads

Wireshark, netcat (`nc`), and the FIFO capture tools from Part 4a.

<details class="move-help" markdown="1">
<summary>Part 6 walkthrough</summary>

### Box 1 · Talk the instructor through it

Start together on the instructor’s Kali screen. Have the instructor start Wireshark on Kali’s range interface. In a terminal on that same box, open the netcat listener and leave it running while the challenge connects.

```bash
nc -lvnp 9001
```

1. In Wireshark, open **Statistics → Conversations → TCP**. Find the row with port **9001** and Kali’s address. The other endpoint is the box sending the message.
2. Select that row and click **Follow Stream**. From the packet list, you can also right-click a packet in that conversation and choose **Follow → TCP Stream**.
3. Read the message as **ASCII**. Compare it with the text in the netcat terminal. Find the challenge’s next IP address, username, and password in the message.

### Continue the chase

Once the class reads the Box 2 clue, continue with your team or stay on the screen share. The instructor sets up the next boxes as you go. For each assigned box, repeat Part 4a with that box’s account, address, and interface. Reuse the FIFO on Kali. Look for the next clue in the traffic arriving at the remote box.

If the next message travels over UDP, choose the **UDP** conversation and **Follow Stream**. For an ICMP echo request, select the packet and read its **Data** in the packet bytes pane. Delete the previous display filter and press **Enter** between clues.

Most boxes have a flag. Check the challenge account’s Desktop for its flag file. At the end of the night, post the challenge usernames, passwords, and flags your group found.

</details>
