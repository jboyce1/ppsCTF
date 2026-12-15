---
layout: home
sidebars: true
title: pps{CyberTechniquesFest}
---
<section class="hero" aria-labelledby="welcome">
  <p class="eyebrow">pps{CyberTechniquesFest} / Pittsburgh cybersecurity</p>
  <h1 id="welcome">Learn the techniques.<br><span>Capture the flag.</span></h1>
</section>
<section id="season" class="participant-season" aria-labelledby="season-title">
  <div id="next-session" class="next-session" aria-live="polite" aria-atomic="true">
    <p class="eyebrow" id="next-status">Your next session</p>
    <h2 id="next-title">Find your meeting below.</h2>
    <p id="next-time">All times are Pittsburgh time (Eastern). The full schedule is always available.</p>
    <div id="next-links" class="next-links"><a href="#season-title">View season schedule ↓</a></div>
  </div>
  <div class="section-heading"><div><h2 id="season-title">Fall 2026 schedule</h2></div><p>Tentative · All times Eastern</p></div>
  <p class="schedule-note">Select a lesson’s resource link to get started. October 31 is confirmed; other dates remain tentative. Competition slots will be announced separately.</p>
{% include schedule-technical.md %}
</section>

<section class="program-introduction" aria-label="About the program">
  <p class="intro">Explicit instruction. Real flags. A technical path from absolute beginner to expert, with the knowledge to understand how each technique works.</p>
  <div class="actions"><a class="button" href="#classes">Start learning →</a><a class="text-link" href="#season">View the fall season ↓</a></div>
  <p class="hero-vcr"><a href="#vcr">Earn evidence for your next opportunity →</a><br>The Verified Competency Record connects demonstrated skills to college, scholarship, and career applications.</p>
  <div class="foundation"><strong>The foundation for every participant.</strong><span>Everyone participating in a Forge event is expected to know the basic techniques taught here. Begin with guided lessons, practice in the environment, and grow into more demanding flag hunts.</span></div>
</section>


<section id="path" aria-labelledby="path-title">
  <div class="section-heading"><div><p class="eyebrow">Techniques Track / pps{CTF} → CyLab</p><h2 id="path-title">Start with the basics. Keep going.</h2></div><p>Absolute beginner → Expert</p></div>
  <div class="learning-grid">
    <article class="learning-step"><p class="eyebrow">01 / Learn</p><h3>Build your foundation.</h3><p>Work through explicit instruction in the classes below. Learn the tools, the technical background, and the basic techniques behind the flags.</p><a href="{{ '/workrole/ssherlock/SSHerlock-move' | relative_url }}">Start with SSHerlock →</a></article>
    <article class="learning-step"><p class="eyebrow">02 / Practice</p><h3>Put it into action.</h3><p>Apply what you know to actual flags. Use mini-challenges, labs, and reviews to build confidence and connect techniques across the pps{CTF} environment.</p><a href="#season">Find a practice session →</a></article>
    <article class="learning-step"><p class="eyebrow">03 / Advance</p><h3>Hunt further.</h3><p>Capture more flags in the environment, tackle harder problems, and progress toward expert challenges and national flag-hunting competitions.</p><a href="#beyond">Explore what comes next →</a></article>
  </div>
</section>

<section id="vcr" class="vcr" aria-labelledby="vcr-title">
  <div class="section-heading"><div><p class="eyebrow">VCR / Verified Competency Record</p><h2 id="vcr-title">Build skills. Leave with evidence.</h2></div></div>
  <p class="vcr-lead">Turn what you demonstrate into something you can take forward: an evidence-backed record for college applications, scholarship consideration, and your résumé.</p>
  <p>CyberTacticsForge manages the Verified Competency Record for events it hosts. Through participation, students can earn verified competencies by demonstrating what they can actually do inside a Forge environment. The VCR translates that observable activity into durable evidence of individual competency.</p>
  <div class="vcr-benefits" aria-label="Ways to use your record">
    <div><strong>College applications</strong><span>Show admissions readers specific skills and the work behind them.</span></div>
    <div><strong>Scholarship opportunities</strong><span>Support applications with demonstrated ability, initiative, and growth.</span></div>
    <div><strong>Résumés &amp; job applications</strong><span>Give employers concrete examples of what you have done and can explain.</span></div>
  </div>
  <div class="vcr-question"><span>The scoreboard answers <strong>“Who won?”</strong></span><span>The VCR answers <strong>“What can this person demonstrably do?”</strong></span></div>
  <div class="vcr-layers">
    <article><p class="eyebrow">01 / Technical competencies</p><h3>Show the skill.</h3><p>Find and analyze an artifact, harden a system, change a configuration, or restore a service. Flags and automated checks can provide evidence of specific accomplishments.</p></article>
    <article><p class="eyebrow">02 / Operational competencies</p><h3>Show your judgment.</h3><p>Diagnose, prioritize, recover, and adapt as conditions change. Service availability, system state, and activity logs can capture work that a single flag cannot.</p></article>
    <article><p class="eyebrow">03 / Professional evidence</p><h3>Explain your work.</h3><p>A GitHub write-up or after-action review (AAR) records what you encountered, what you did, and what you learned—especially during CyberTacticsEngagement.</p></article>
  </div>
  <details class="vcr-detail"><summary>How demonstrated work becomes a verified record</summary>
    <div class="vcr-detail-body">
      <p>Each challenge starts with an <strong>intent</strong>: the competency the participant should demonstrate. Evidence requirements follow that intent and the actual source environment.</p>
      <ol class="vcr-flow" aria-label="Competency verification process"><li>Intent</li><li>Evidence sources</li><li>Validation</li><li>Competency record</li></ol>
      <p>Flags can show discovery or analysis. State checks show whether a required change succeeded. Uptime shows whether a service stayed available. Telemetry and event logs show activity. A participant’s AAR adds explanation and reflection. Together, these can support one competency record; competition scoring remains separate.</p>
      <div class="vcr-example">
        <p class="eyebrow">Illustrative competency / Network service recovery</p>
        <h3>Restore SSH while preserving firewall protection.</h3>
        <p>Evidence could show that the participant diagnosed the outage, restored the service, allowed access from the management network, and preserved the restriction on public access. The record connects the demonstrated competency to its environment, supporting evidence, and verification.</p>
      </div>
      <p><strong>Your record reflects your contribution.</strong> Individual environments provide clearer attribution. In collaborative force-on-force events, team outcomes need evidence of the individual’s actions, supported by their own GitHub artifact or AAR. A team result alone cannot establish what each participant demonstrated.</p>
    </div>
  </details>
  <p class="vcr-close">Participation creates the opportunity. Demonstrated competency gives you evidence to carry into your next application.</p>
</section>

<section id="classes" aria-labelledby="classes-title">
  <div class="section-heading"><div><p class="eyebrow">The technical foundation</p><h2 id="classes-title">Your class directory.</h2></div><p>Open a lesson and get to work.</p></div>
  <div class="class-grid">
    <a class="class-card" href="{{ '/workrole/ssherlock/SSHerlock-move' | relative_url }}"><span class="eyebrow">Network</span><strong>SSHerlock</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/hashhound/HashHound-move' | relative_url }}"><span class="eyebrow">Host</span><strong>HashHound</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/cybercartographer/CyberCartographer' | relative_url }}"><span class="eyebrow">Network</span><strong>CyberCartographer</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/msdisin/MsDisin-move' | relative_url }}"><span class="eyebrow">Host</span><strong>MsDisin</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/langeist/LANgeist-move' | relative_url }}"><span class="eyebrow">Network</span><strong>LANgeist</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/malchemist/MALchemist-move' | relative_url }}"><span class="eyebrow">Host</span><strong>MALchemist</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/portalord/Portalord-move' | relative_url }}"><span class="eyebrow">Network</span><strong>Portalord</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/8ball/8ball-move' | relative_url }}"><span class="eyebrow">Host</span><strong>8ball</strong><span>Open lesson →</span></a>
    <a class="class-card" href="{{ '/workrole/cyberus/cyberus' | relative_url }}"><span class="eyebrow">Host</span><strong>Cyberus</strong><span>Open lesson →</span></a>
  </div>
</section>



<section id="beyond" aria-labelledby="beyond-title">
  <div class="section-heading"><div><p class="eyebrow">Take Pittsburgh further</p><h2 id="beyond-title">Where the techniques can take you.</h2></div></div>
  <div class="track-grid">
    <article class="track technical"><p class="eyebrow">Keep hunting flags</p><h3>Go beyond the local range.</h3><p>Build toward national flag-hunting competitions, including opportunities through Carnegie Mellon University’s CyLab Security Academy. Bring Pittsburgh’s talent to a wider stage.</p><p class="destination"><strong>A possible career direction</strong>Bug bounty hunting and code-focused red teaming.</p><a class="text-link" href="https://www.cylabacademy.org/">Explore CyLab Security Academy ↗</a></article>
    <article class="track operational"><p class="eyebrow">Put your foundation to work</p><h3>Ready for the Tactics Track?</h3><p>Use your technical competency in a live team environment. Follow the Tactics Track at ForgeOps: build defensive skills through CyberPatriot, then attack and defend in CyberTacticsEngagement as a Digital Operations Group.</p><a class="text-link" href="https://cybertacticsforge.org/programs/">Explore the Tactics Track at ForgeOps →</a></article>
  </div>
</section>

<section class="community" aria-labelledby="community-title">
  <p class="eyebrow">Built with community</p><h2 id="community-title">Pittsburgh talent. Shared effort.</h2>
  <p>With appreciation for Carnegie Mellon University’s CTF community and BlackGirlsHack for supplying coaches and mentors.</p>
</section>
