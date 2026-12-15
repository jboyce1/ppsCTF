---
layout: move
title: 8ball
---

<p><strong>MOVE edition.</strong> <a href="{{ '/workrole/8ball/8ball' | relative_url }}">Open the original lesson</a>.</p>

# 8ball

**Focus** Steganography<br>
**Skill** Hide and recover messages in JPEGs with ZIP and Steghide.<br>
**Activity** Trade pictures on Boyce’s Ubuntu desktop, then reveal what each picture holds.

<div style="text-align: center;">
  <img src="{{ 'workrole/8ball/images/8ball-heading.jpg' | relative_url }}" alt="8ball" style="max-width: 80%; height: auto;">
</div>

Use the Ubuntu address Boyce gives you in place of `10.15.x.x`. Start each round in a fresh folder so the example filenames stay separate.

<details class="move-help" markdown="1">
<summary>Boyce’s setup · Choose one option on Ubuntu</summary>

Open a terminal in `/home/ubuntu/Desktop` on the classroom VM. Both options create the five folders here and enable password authentication for SSH and SCP. Use the class share only on the isolated range.

**Option 1 · Miniserve and SSH**

This installs miniserve for the current user on x86-64 Ubuntu. Anyone who can reach port 8080 can browse the current directory, download, upload and create folders. Keep only class material here. Leave the terminal open and press Ctrl+C to stop miniserve.

~~~bash
mkdir -p part_1+2 part_3+4 part_5+6ab steggy_challenge practice+explore && sudo sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication yes/' /etc/ssh/sshd_config && sudo systemctl restart ssh && mkdir -p ~/.local/bin && wget -O ~/.local/bin/miniserve https://github.com/svenstaro/miniserve/releases/download/v0.35.0/miniserve-0.35.0-x86_64-unknown-linux-musl && chmod +x ~/.local/bin/miniserve && ~/.local/bin/miniserve . -p 8080 --upload-files --mkdir
~~~

**Option 2 · SSH and SCP only**

~~~bash
mkdir -p part_1+2 part_3+4 part_5+6ab steggy_challenge practice+explore && sudo sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication yes/' /etc/ssh/sshd_config && sudo systemctl restart ssh
~~~

Both options use the class SSH command. It needs an installed SSH server and a matching PasswordAuthentication line. An earlier Ubuntu configuration snippet can take precedence. Check access from a team VM before starting. Give the download cue verbally. Both options allow downloads as soon as files appear.

</details>

---

# Part 1 · Hide a message

<section class="move-card" aria-label="Part 1 · Hide a message MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Get a secret message onto Boyce’s Ubuntu desktop inside an ordinary picture.</dd>
<dt><span>O</span> Objective</dt><dd>Append a ZIP containing your message to the JPEG. Upload the finished picture to <code>part_1+2</code>.</dd>
<dt><span>V</span> Validation</dt><dd>Your upload opens as a picture and your filename appears in the shared folder.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>What would a classmate see if they opened only the picture?</dd>
</dl>
</section>

## Required tools and practice files

`nano`, `zip`, `cat`, `scp` and the 8ball JPEG

~~~bash
wget -O image.jpg https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/images/1382340518-8ball_secrettojpg.jpg
~~~

<details class="move-help" markdown="1">
<summary>Part 1 walkthrough</summary>

Step 1) Navigate to the directory with your image in it     
either :    
open terminal from the directory you want to be in (get to folder, right click an select “open terminal here”)    
OR    
open terminal ( Ctrl + Alt + t) and ls cd your way to the directory        
    
Step 2) Create and edit the text document    

<div class="terminal"> nano secretmessage.txt </div> 
    
type your message    
save your message (ctrl+x, then Y then ENTER)    
    
Step 3) Create a directory    
<div class="terminal"> mkdir secretdirectory </div>
    
Step 4) Move the message to the directory 
<div class="terminal"> mv secretmessage.txt secretdirectory </div>

Step 5) zip the directory    
<div class="terminal"> zip -r secret.zip secretdirectory </div>
    
Step 6) Remove old directory    
<div class="terminal"> rm secretdirectory -rf </div>
    
Step 7) Concatenate the zipped file with the image    
<div class="terminal"> cat image.jpg secret.zip > definatlyjustapicture.jpg </div>
Step 8) Delete the old zipped file    
<div class="terminal"> rm secret.zip </div>

<div style="text-align: center;">
  <img src="{{ 'workrole/8ball/images/2244832679-zip-to-hide-1.png' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>

Replace `NAME` with a name that distinguishes your upload.

~~~bash
scp definatlyjustapicture.jpg ubuntu@10.15.x.x:/home/ubuntu/Desktop/part_1+2/NAME.jpg
~~~

</details>

---

# Part 2 · Show and tell

<section class="move-card" aria-label="Part 2 · Show and tell MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Find out what someone else slipped into a picture.</dd>
<dt><span>O</span> Objective</dt><dd>Wait until everyone has uploaded and Boyce gives the go-ahead. Use SCP to download a classmate’s JPEG from <code>part_1+2</code> and unzip it.</dd>
<dt><span>V</span> Validation</dt><dd>You can read the message inside <code>secretdirectory</code>.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>At show and tell, show the picture first. Let the class guess before you read the message.</dd>
</dl>
</section>

## Required tools and practice files

`scp`, `unzip` and a classmate’s Part 1 picture

<details class="move-help" markdown="1">
<summary>Part 2 walkthrough</summary>

Replace `NAME.jpg` with the filename of a classmate’s upload.

~~~bash
scp ubuntu@10.15.x.x:/home/ubuntu/Desktop/part_1+2/NAME.jpg imagefile.jpg
~~~

Step 1)  Open a terminal and navigate to the folder that your image with an embedded zip file is in    
Step 2) unzip the file    
<div class="terminal"> unzip imagefile.jpg </div>
      
Step 3) Inspect/read the message

An “extra bytes” warning can appear because the JPEG comes before the ZIP. Check for the extracted message.

~~~bash
cat secretdirectory/secretmessage.txt
~~~

</details>

---

# Part 3 · Hide a little-known fact

<section class="move-card" aria-label="Part 3 · Hide a little-known fact MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Surprise the class with a true fact about yourself that you’re comfortable sharing.</dd>
<dt><span>O</span> Objective</dt><dd>Hide the fact in a password-protected ZIP inside a JPEG. Choose one to four lowercase letters for this exercise.</dd>
<dt><span>V</span> Validation</dt><dd>Your picture is in <code>part_3+4</code> and the ZIP asks for a password when you extract it.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>What can someone still see before they enter the password?</dd>
</dl>
</section>

## Required tools and practice files

`nano`, `zip`, `cat`, `scp` and the 8ball table JPEG

~~~bash
wget -O image.jpg https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/images/8ballontable.jpg
~~~

<details class="move-help" markdown="1">
<summary>Part 3 walkthrough</summary>

Step 1) Navigate to the directory with your image in it     
    
open terminal from the directory you want to be in (get to folder, right click an select “open terminal here”)    
OR    
open terminal ( Ctrl + Alt + t) and ls cd your way to the directory    
      
Step 2) Create and edit the text document
<div class="terminal"> nano secretmessage.txt  </div>
type your message    
save your message (ctrl+x, then Y then ENTER)    
    
Step 3) zip the directory    
<div class="terminal"> zip -e secret.zip secretmessage.txt </div>
type your password (only use 3-4 lowercase letters if you want to try to crack it later)    
    
<div style="text-align: center;">
  <img src="{{ 'workrole/8ball/images/1576872491-zip--e-to-password-protect.png' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>   
    
Step 4) Remove old directory    
<div class="terminal"> rm secretmessage.txt -rf </div>
     
Step 5) Concatenate the zipped file with the image    
<div class="terminal"> cat image.jpg secret.zip > newimagename.jpg </div>
    
Step 6) Delete the old zipped file    
<div class="terminal"> rm secret.zip    </div>

Replace `NAME` with a name that distinguishes your upload.

~~~bash
scp newimagename.jpg ubuntu@10.15.x.x:/home/ubuntu/Desktop/part_3+4/NAME.jpg
~~~

</details>

---

# Part 4 · Find the fact

<section class="move-card" aria-label="Part 4 · Find the fact MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Discover something unexpected about a classmate.</dd>
<dt><span>O</span> Objective</dt><dd>Download a picture from <code>part_3+4</code>. Find the ZIP header and separate the archive from the JPEG.</dd>
<dt><span>V</span> Validation</dt><dd>You can point to the first ZIP entry and read the fact once the author shares the exercise password.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>Back in the main meeting, share both the exercise password and the hidden fact.</dd>
</dl>
</section>

## Required tools and practice files

`scp`, `grep`, `dd`, `unzip` and a classmate’s Part 3 picture

<details class="move-help" markdown="1">
<summary>Part 4 walkthrough</summary>

Replace `NAME.jpg` with the filename of a classmate’s upload.

~~~bash
scp ubuntu@10.15.x.x:/home/ubuntu/Desktop/part_3+4/NAME.jpg imagefile.jpg
~~~

The first two bytes of a ZIP local file header spell `PK` in ASCII (`50 4B` in hex). Look for the full four-byte signature.

~~~bash
grep -aobP '\x50\x4B\x03\x04' imagefile.jpg
~~~

The number before the colon is a decimal byte offset. Replace `OFFSET` with the offset of the first ZIP header.

~~~bash
dd if=imagefile.jpg of=newzipfile.zip bs=1 skip=OFFSET
~~~

Enter the exercise password when prompted.

~~~bash
unzip newzipfile.zip
~~~

~~~bash
cat secretmessage.txt
~~~

</details>

---

# Part 5 · Hide something with Steghide

<section class="move-card" aria-label="Part 5 · Hide something with Steghide MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Give a classmate a picture with a surprise inside.</dd>
<dt><span>O</span> Objective</dt><dd>Use Steghide to embed anything you’d like to share. Use one to four lowercase letters for the passphrase.</dd>
<dt><span>V</span> Validation</dt><dd>Your finished JPEG is in <code>part_5+6ab</code> and still opens as a picture.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>Which file changed when Steghide finished?</dd>
</dl>
</section>

## Required tools and practice files

`nano`, `steghide` (already on the range), `scp` and the dinosaur JPEG

~~~bash
wget -O HardaTack1.jpg https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/images/steghide2-image.jpg
~~~

<details class="move-help" markdown="1">
<summary>Part 5 walkthrough</summary>

Write your message. Save with Ctrl+X, Y, then Enter.

~~~bash
nano messagetohide.txt
~~~

Enter your short exercise passphrase twice. Steghide writes the result back to the JPEG.

~~~bash
steghide embed -ef messagetohide.txt -cf HardaTack1.jpg
~~~

Replace `NAME` with a name that distinguishes your upload.

~~~bash
scp HardaTack1.jpg ubuntu@10.15.x.x:/home/ubuntu/Desktop/part_5+6ab/NAME.jpg
~~~

</details>

---

# Part 6a · Open a classmate’s picture

<section class="move-card" aria-label="Part 6a · Open a classmate’s picture MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Find what a classmate hid with Steghide.</dd>
<dt><span>O</span> Objective</dt><dd>Download their JPEG from <code>part_5+6ab</code> and extract the file with the creator’s exercise passphrase.</dd>
<dt><span>V</span> Validation</dt><dd>You can open the extracted file and describe what was hidden.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>What did the picture give away before you opened the hidden file?</dd>
</dl>
</section>

## Required tools and practice files

`scp`, `steghide` and a Part 5 picture

<details class="move-help" markdown="1">
<summary>Part 6a walkthrough</summary>

Replace `NAME.jpg` with the filename of a classmate’s upload.

~~~bash
scp ubuntu@10.15.x.x:/home/ubuntu/Desktop/part_5+6ab/NAME.jpg imagefile.jpg
~~~

Enter the exercise passphrase when prompted. Open the filename Steghide reports.

~~~bash
steghide extract -sf imagefile.jpg
~~~

</details>

---

# Part 6b · Try a second picture

<section class="move-card" aria-label="Part 6b · Try a second picture MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Find what a different classmate hid with Steghide.</dd>
<dt><span>O</span> Objective</dt><dd>Download their JPEG from <code>part_5+6ab</code> and extract the file with the creator’s exercise passphrase.</dd>
<dt><span>V</span> Validation</dt><dd>You can open the extracted file and describe what was hidden.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>How did getting the file out differ from the ZIP round?</dd>
</dl>
</section>

## Required tools and practice files

`scp`, `steghide` and a Part 5 picture

<details class="move-help" markdown="1">
<summary>Part 6b walkthrough</summary>

Replace `NAME.jpg` with the filename of a classmate’s upload.

~~~bash
scp ubuntu@10.15.x.x:/home/ubuntu/Desktop/part_5+6ab/NAME.jpg imagefile.jpg
~~~

Enter the exercise passphrase when prompted. Open the filename Steghide reports.

~~~bash
steghide extract -sf imagefile.jpg
~~~

</details>

---

# Steggy Team Challenge

<section class="move-card" aria-label="Steggy Team Challenge MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Give your team a mascot that can speak for you.</dd>
<dt><span>O</span> Objective</dt><dd>Work together over SSH in <code>steggy_challenge</code>. Hide the four team files in your mascot JPEG using an unencrypted ZIP.</dd>
<dt><span>V</span> Validation</dt><dd>The folder holds all your team files and the finished mascot. Unzipping the mascot reveals all four answers.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>What makes your mascot a good fit for your team?</dd>
</dl>
</section>

## Required tools and practice files

`ssh`, `scp`, `nano`, `zip`, `cat`, `unzip` and your team’s JPEG

<details class="move-help" markdown="1">
<summary>Steggy Team Challenge walkthrough</summary>

You will need to SSH into the same Ubuntu machine to make this happen:    
    
Step 1) Pick a mascot (any jpg, can be AI generated but may need to use online converter)    
Step 2) Pick a jpg image to be the mascot (this will be your stegomascot)    
Step 3) Pick a motto - create a file called “motto.txt”    
Step 4) Tell me what your strengths are - create a file called “stengths.txt”    
Step 5) Tell me what your weaknesses are- create a file called “weaknesses.txt”    
Step 6) Tell me why you're better than the other teams! (create a file called “better.txt”    
Step 7) zip them all, unencrypted into the image of your mascot (step 1 from tonight)

Replace `TEAM` with your team name. Keep your files together so the other teams can use the same filenames.

~~~bash
ssh ubuntu@10.15.x.x
~~~

~~~bash
cd /home/ubuntu/Desktop/steggy_challenge
~~~

~~~bash
mkdir -p TEAM
~~~

~~~bash
cd TEAM
~~~

From a local terminal, upload your chosen JPEG. Replace `mascot.jpg` on the left with its local filename.

~~~bash
scp mascot.jpg ubuntu@10.15.x.x:/home/ubuntu/Desktop/steggy_challenge/TEAM/mascot.jpg
~~~

Back in the SSH session, create the four files. Keep the original spelling of `stengths.txt`.

~~~bash
nano motto.txt
~~~

~~~bash
nano stengths.txt
~~~

~~~bash
nano weaknesses.txt
~~~

~~~bash
nano better.txt
~~~

Combine them with the mascot and check the file list.

~~~bash
zip team.zip motto.txt stengths.txt weaknesses.txt better.txt
~~~

~~~bash
cat mascot.jpg team.zip > stegomascot.jpg
~~~

~~~bash
unzip -l stegomascot.jpg
~~~

</details>

---

# Practice &amp; Explore

<section class="move-card" aria-label="Practice &amp; Explore MOVE">
<dl>
<dt><span>M</span> Mission</dt><dd>Good luck going down this rabbit hole. It gets wild.</dd>
<dt><span>O</span> Objective</dt><dd>Stay on the same call, but follow the clues on your own. Find everything hidden in the five starting files.</dd>
<dt><span>V</span> Validation</dt><dd>You can trace each discovery back to the clue that led you there.</dd>
<dt><span>E</span> Explain / Expand / Explore</dt><dd>Which discovery made you go back and look at something twice?</dd>
</dl>
</section>

## Required tools and practice files

Use the tools from this lesson. Start with these five files.

<div style="text-align: center;">
  <img src="{{ 'workrole/8ball/challenges/PracticeandExplore/ThisManLooksLikeARabbitHole.jpeg' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>

~~~bash
wget https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/challenges/PracticeandExplore/ThisManLooksLikeARabbitHole.jpeg
~~~

Interesting Read:

~~~bash
wget https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/challenges/PracticeandExplore/InterestingRead_OpenWithFireFox.pdf
~~~

<div style="text-align: center;">
  <img src="{{ 'workrole/8ball/challenges/PracticeandExplore/LookAtThisGuy.jpg' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>

~~~bash
wget https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/challenges/PracticeandExplore/LookAtThisGuy.jpg
~~~

<div style="text-align: center;">
  <img src="{{ 'workrole/8ball/challenges/PracticeandExplore/StrappingYoungLad.jpg' | relative_url }}" alt="" style="max-width: 80%; height: auto;">
</div>

~~~bash
wget https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/challenges/PracticeandExplore/StrappingYoungLad.jpg
~~~

<div style="text-align: center;">
  <img src="{{ 'workrole/8ball/challenges/PracticeandExplore/Puthoff_Harold.jpg' | relative_url }}" alt="" style="max-width: 50%; height: auto;">
</div>

~~~bash
wget https://raw.githubusercontent.com/jboyce1/ppsCTF/main/workrole/8ball/challenges/PracticeandExplore/Puthoff_Harold.jpg
~~~
