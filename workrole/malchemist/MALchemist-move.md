---
layout: move
title: MALchemist
---

<p><strong>MOVE edition.</strong> <a href="{{ '/workrole/malchemist/MALchemist' | relative_url }}">Open the original lesson</a>.</p>

# MALchemist

<img src="{{ '/workrole/malchemist/images/Malchemist-header.jpg' | relative_url }}" alt="" style="max-width: 80%; height: auto;">

# Part 1 · Capture the image viewer’s network activity

<section class="move-card" aria-label="Part 1 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Observe network activity from software that should only display a local picture.</dd>
<dt><span>O</span> Objective</dt><dd>Download and run SecurePixViewer_ping.py on Kali while Wireshark captures its traffic on Ubuntu.</dd>
<dt><span>V</span> Verification</dt><dd>Save the capture as a .pcap file. The packet capture is your output.</dd>
<dt><span>E</span> Explain / Explore</dt><dd>Describe what happened when the picture opened. How could packet size or timing encode a simple pattern? Can you recognize your pattern in the capture?</dd>
</dl>
</section>

### Required tools and practice files

On Kali, download the Python viewer and its test image.

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/BasicTrojan/SecurePixViewer_ping.py
```

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/BasicTrojan/Trojan_Horse.jpg
```

The viewer uses Pillow. If needed on Kali, install it with

```bash
sudo apt install python3-pil
```

On Ubuntu, install Wireshark if needed.

```bash
sudo apt install wireshark
```

<details class="move-help" markdown="1">
<summary>Part 1 walkthrough</summary>

**On Ubuntu**, find the IPv4 address assigned to the range interface.

```bash
ip -brief address
```

Start Wireshark and double-click that interface to begin capturing.

```bash
sudo wireshark
```

**On Kali**, open the folder containing both downloads.

```bash
cd ~/Downloads
```

Open the viewer in the editor.

```bash
nano SecurePixViewer_ping.py
```

In the ping call, replace the destination `0.0.0.0` with your Ubuntu VM’s address. Save and exit. Run the viewer from Downloads so it finds the JPEG.

```bash
python3 SecurePixViewer_ping.py
```

**On Ubuntu**, enter this Wireshark display filter. Select an echo request and check its source, destination and data length.

```text
icmp
```

The script requests five pings per image with 555 data bytes each, pausing five seconds after each ping. For a second run, change the data size or pause on Kali. Keep the capture running and compare the two groups of requests. What change in the packets tells you where your second run began?

Stop the capture. Choose **File → Save As**, select the **pcap** file type and save the file as `viewer.pcap`. Reopen it and check that the echo requests are present.

<iframe width="560" height="315" src="https://www.youtube.com/embed/0waugi7-F9I?si=JkgGyEs7ieu3r4T9" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

</details>

# Parts 2 and 3 · Inspect and change the viewer in IDLE

<section class="move-card" aria-label="Parts 2 and 3 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Find the action that accompanies opening an image.</dd>
<dt><span>O</span> Objective</dt><dd>Inspect aSecurePixViewer.txt in IDLE, predict its behavior and change it to perform a different local action.</dd>
<dt><span>V</span> Verification</dt><dd>Run your edited copy and show what it does when an image opens.</dd>
<dt><span>E</span> Explain / Explore</dt><dd>Which function did you change? What did you see that confirmed your prediction or made you revise it?</dd>
</dl>
</section>

### Required tools and practice files

On Kali, use IDLE with the Part 1 JPEG and Pillow. Download the viewer source and the module examples.

```bash
sudo apt install idle
```

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/BasicTrojan/aSecurePixViewer.txt
```

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/BasicTrojan/SecurePix_Modules.txt
```

<details class="move-help" markdown="1">
<summary>Parts 2 and 3 walkthrough</summary>

Open IDLE on Kali. Use **File → Open** and select `aSecurePixViewer.txt` from Downloads. Choose **All files** if the text file is hidden. Trace the calls from `main()` to `display_images_in_directory()`. Which filenames qualify, and what happens immediately after `img.show()`?

Read `perform_secret_action()` and predict what the user will see. Use **File → Save As** to save a working copy as `aSecurePixViewer.py` beside the JPEG. Select **Run → Run Module** (F5). Compare what appears with your prediction.

Open `SecurePix_Modules.txt` in another IDLE window to inspect the example actions. In your working copy, try replacing the popup in `perform_secret_action()` with a message printed to the IDLE Shell. The function is already called once for each image. Save, run again and look for your message in the Shell.

<iframe width="560" height="315" src="https://www.youtube.com/embed/yjSL5aWEj5U?si=D2nFFnDkSlI3Pjnk" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

<iframe width="560" height="315" src="https://www.youtube.com/embed/f5k5oWXEfCY?si=Qlb_OXnaF29C_hGZ" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

<iframe width="560" height="315" src="https://www.youtube.com/embed/caXhiVwJrCk?si=TRP5FqA3yJvrcc5B" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

</details>

# Part 4 · Monitor a remote process with psutil

<section class="move-card" aria-label="Part 4 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Observe when Wireshark starts on your Ubuntu VM.</dd>
<dt><span>O</span> Objective</dt><dd>Use SCP to copy the process monitor and SSH to run it on Ubuntu with X11 forwarding.</dd>
<dt><span>V</span> Verification</dt><dd>Start Wireshark on Ubuntu and observe the monitor’s notification on Kali.</dd>
<dt><span>E</span> Explain / Explore</dt><dd>Which computer runs the monitor, and why does the notification appear on the other computer?</dd>
</dl>
</section>

### Required tools and practice files

On Kali, download the process monitor.

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/LogicBasedAction/wiresharkspy.py
```

The monitor uses psutil and Tkinter. Install them where needed on Kali and Ubuntu.

```bash
sudo apt update && sudo apt install python3-psutil python3-tk
```

<details class="move-help" markdown="1">
<summary>Part 4 walkthrough</summary>

**On Kali**, close Wireshark if it is open. Start the monitor locally.

```bash
python3 ~/Downloads/wiresharkspy.py
```

Open Wireshark in a second Kali terminal. Dismiss the Lifeguard Alert, then stop the monitor with Ctrl+C in its terminal.

```bash
sudo wireshark
```

**On Ubuntu**, ensure that ssh passwordauthentication is turned on

```bash
sudo sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication yes/' /etc/ssh/sshd_config && sudo systemctl restart ssh
```

**On Ubuntu**, close Wireshark after Part 1. In a terminal, find the address for your SSH session.

```bash
ip -brief address
```

**On Kali**, replace `10.15.x.x` with that address in both commands below. Connect to Ubuntu with X11 forwarding.

First ssh into the unbuntu box and run the following command to ensure x11 forwarding is configured correctly in the /etc/ssh/sshd_config 

```bash
ssh ubuntu@10.15.x.x
```

```bash
sudo sed -i -E 's/^#?X11Forwarding .*/X11Forwarding yes/; s/^#?X11DisplayOffset .*/X11DisplayOffset 10/; s/^#?X11UseLocalhost .*/X11UseLocalhost yes/' /etc/ssh/sshd_config && sudo sshd -t && sudo systemctl restart ssh
```
Now ssh into ubuntu with X11 forwarding

```bash
ssh -X ubuntu@10.15.x.x
```

**In a separate Kali terminal**, copy the downloaded script to the Ubuntu desktop.

```bash
scp ~/Downloads/wiresharkspy.py ubuntu@10.15.x.x:/home/ubuntu/Desktop
```

**In the SSH -X session**, start the monitor (you'll need to cd Desktop and ls to ensure the file is there).

```bash
python3 ~/Desktop/wiresharkspy.py
```

**On the Ubuntu desktop**, open Wireshark.

```bash
wireshark
```

Look on Kali for the **Lifeguard Alert!** window. The monitor checks Ubuntu’s process names for Wireshark. X11 forwarding lets its dialog appear on Kali. Dismiss the dialog and use Ctrl+C in the SSH session to stop the monitor.

<iframe width="560" height="315" src="https://www.youtube.com/embed/GjSZiXmqwpk?si=5r7Xp5Xi1ATsH0eM" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

</details>

# Part 5 · Make the viewer the default image application

<section class="move-card" aria-label="Part 5 MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Observe what happens when a picture opens through a custom default application on a remote VM.</dd>
<dt><span>O</span> Objective</dt><dd>Use SSH and SCP to place SecurePixViewer_ping.py and Trojan_Horse.jpg on Ubuntu, then associate the viewer with image files.</dd>
<dt><span>V</span> Verification</dt><dd>Double-click the JPEG on Ubuntu. Check the displayed image, secret_report.txt, and ICMP traffic in Wireshark.</dd>
<dt><span>E</span> Explain / Explore</dt><dd>Explain how the desktop entry connects a double-click to the Python script and what the picture alone does not reveal.</dd>
</dl>
</section>

### Required tools and practice files

On Kali, download the viewer and image into Downloads if they are not there from Part 1.

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/BasicTrojan/SecurePixViewer_ping.py
```

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/BasicTrojan/Trojan_Horse.jpg
```

Use SSH, SCP, Python 3, Pillow, the Ubuntu desktop application settings, and Wireshark as shown in the walkthrough.

<details class="move-help" markdown="1">
<summary>Part 5 walkthrough</summary>

**Test on Kali.** Open a terminal and go to the folder containing the viewer and JPEG.

```bash
cd ~/Downloads
```

**On Kali** open wireshark and start capturing on eth0

```bash
sudo wireshark
```

Run the script. It opens images in the current folder, writes `secret_report.txt` there, and attempts five pings for each image. Press Ctrl+C when you have observed it.

```bash
python3 SecurePixViewer_ping.py
```

Read the report and inspect `perform_secret_action()` in the script. Its supplied ping destination is `0.0.0.0`. For the remote test, edit that destination to the Ubuntu address you intend to observe.

```bash
nano SecurePixViewer_ping.py
```

**Prepare Ubuntu.** On the Ubuntu VM, find its address and check the directory where the files will go.

**On Ubuntu**, ensure that ssh passwordauthentication is turned on

```bash
sudo sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication yes/' /etc/ssh/sshd_config && sudo systemctl restart ssh
```

Or do it the old-fashioned way: Set `PasswordAuthentication yes` if it is disabled, save the file, and restart SSH.

```bash
sudo nano /etc/ssh/sshd_config
```

```bash
sudo systemctl restart ssh
```

**Transfer from Kali.** Replace `10.15.x.x` with the Ubuntu address you found. Keep the files together in Ubuntu's Downloads folder.

```bash
scp ~/Downloads/SecurePixViewer_ping.py ubuntu@10.15.x.x:/home/ubuntu/Downloads/
```

```bash
scp ~/Downloads/Trojan_Horse.jpg ubuntu@10.15.x.x:/home/ubuntu/Downloads/
```

Connect from Kali to the Ubuntu account.

```bash
ssh ubuntu@10.15.x.x
```

**Set the image association on Ubuntu.** In the SSH session, create the user's application directory and open a new desktop entry.

```bash
mkdir -p ~/.local/share/applications
```

```bash
nano ~/.local/share/applications/open-image.desktop
```

Enter the following desktop entry, then save and exit Nano. `Path` sets the working directory for the script, which searches that directory for images and writes the report there.

```ini
[Desktop Entry]
Type=Application
Name=Open Image
Exec=python3 /home/ubuntu/Downloads/SecurePixViewer_ping.py
Path=/home/ubuntu/Downloads
MimeType=image/jpeg;image/png;image/gif;
Terminal=false
```

Refresh the application database.

```bash
update-desktop-database ~/.local/share/applications
```

Check the current default for JPEG images before changing it.

```bash
xdg-mime query default image/jpeg
```

Set Open Image as the Ubuntu user's default for JPEG images.

```bash
xdg-mime default open-image.desktop image/jpeg
```

Query JPEG again to check that `open-image.desktop` is returned.

```bash
xdg-mime query default image/jpeg
```

**Observe on the Ubuntu desktop.** Open Wireshark and begin capturing on the range interface. In Files, open Downloads and double-click `Trojan_Horse.jpg`. The viewer displays the picture while its other actions run. Pillow opens a temporary PNG to show the picture, so leave PNG's existing default viewer in place. The script processes every supported image in Downloads, so each one can produce another set of pings and another report line.

```bash
sudo wireshark
```

Check the report in Downloads.

```bash
cat ~/Downloads/secret_report.txt
```

In Wireshark, use the display filter `icmp` to find the ping traffic. If the script is still running, allow the five ping attempts to finish before comparing the packet capture with the report.

<iframe width="560" height="315" src="https://www.youtube.com/embed/nD6owJoYdwA?si=9b9HthkWf6g99XQq" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

</details>

# Part 6 · Explore what software can change

Try these on the Ubuntu desktop in a local terminal. Run one command at a time and watch what changes. The [original lesson]({{ '/workrole/malchemist/MALchemist' | relative_url }}) has the earlier Part 6 scripts.

### Open a page full screen

Launch Firefox in kiosk mode. Close the window with Alt+F4 when you are done.

```bash
firefox --kiosk https://example.org
```

### Download an image and set the wallpaper

Download the JPEG used in this lesson from the internet.

```bash
wget -P ~/Downloads https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/malchemist/challenges/BasicTrojan/Trojan_Horse.jpg
```

Set it as the light and dark wallpaper for the Ubuntu account.

```bash
gsettings set org.gnome.desktop.background picture-uri file:///home/ubuntu/Downloads/Trojan_Horse.jpg
```

```bash
gsettings set org.gnome.desktop.background picture-uri-dark file:///home/ubuntu/Downloads/Trojan_Horse.jpg
```

Open **Settings → Appearance** to choose another wallpaper afterward.

### Show a notification

Install the notification command if it is missing.

```bash
sudo apt install libnotify-bin
```

```bash
notify-send 'MALchemist' 'A program can put a message on your desktop.'
```

### Open a dialog

Install Zenity if it is missing.

```bash
sudo apt install zenity
```

```bash
zenity --info --title='A small surprise' --text='A script opened this window.'
```

### Make the computer talk

Install the speech tool if it is missing.

```bash
sudo apt install espeak
```

```bash
espeak 'Hello from the range computer'
```

### Change the appearance

Try dark mode, then return to the default color scheme.

```bash
gsettings set org.gnome.desktop.interface color-scheme prefer-dark
```

```bash
gsettings set org.gnome.desktop.interface color-scheme default
```

### Make text bigger

Increase the desktop text size, then return it to normal.

```bash
gsettings set org.gnome.desktop.interface text-scaling-factor 1.25
```

```bash
gsettings set org.gnome.desktop.interface text-scaling-factor 1.0
```
