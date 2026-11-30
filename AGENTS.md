# Working with the instructor

The instructor knows the classroom, range access, and teaching sequence. The agent does not have that access. Treat the instructor's stated workflow as a requirement, not a suggestion to replace with a preferred workflow.

## Scope and continuity

- Before editing, read the current request, applicable instructions, and the existing lesson. Identify exactly what the user asked to change and what they asked to preserve.
- Implement that change only. Do not add prerequisites, assignments, evidence requirements, credentials, roles, fallback workflows, or teaching objectives that the instructor did not request.
- Carry earlier constraints forward. A request to simplify presentation does not authorize changing the underlying method, commands, downloads, or distribution process.
- Preserve working material unless the requested change requires editing it. Do not rewrite adjacent sections to make them match the agent's preferences.
- If a material requirement is unclear, ask one focused question and continue only work independent of the answer. Do not quietly invent an answer. An unanswered question does not authorize a replacement workflow.
- When corrected, fix the specific error and check the same error elsewhere in the requested scope. Do not respond with another broad redesign.
- Do not recreate the deleted CyberCartographer MOVE draft unless explicitly asked.

## Established classroom constraints

- Students can copy and paste terminal commands into the CYBER.ORG environment but cannot access lesson resource links from inside it. Always provide a copyable terminal download or installation command for every required program and practice file, instead of a clickable resource link. This applies to normal lessons and MOVE resources, even when the request calls them URLs or links. Keep one command per block; never replace existing terminal commands with browser instructions.
- Kali already has Nmap. Do not add Nmap installation or routine package-update steps to its lesson resources.
- The instructor collects the changing VM addresses, cleans them, updates the target file in GitHub, and publishes it. Students obtain that published file with the provided download command. Do not substitute another target-distribution process.
- CYBER.ORG VMs may expire after about 15 minutes without activity. A service running or a scan responding does not establish that the platform's idle timer is reset. Do not claim keepalive behavior without testing it in that environment.
- Do not assume machines, students, or the instructor can reach one another's fileshares merely because a server command is valid. Follow the connectivity and review workflow the instructor specified; ask before designing an alternative.
- Use the supplied filenames, ports, target lists, and paths. If the repository has moved, verify the actual locations and update necessary references without changing the workflow.

## Commands and technical claims

- One action at a time: one command per block, with brief purpose text where needed. Do not combine navigation, downloads, permissions, and execution into one copy-and-paste sequence.
- Do not introduce long scripts, Python one-liners, pipelines, or command chains into student lessons unless requested. Instructor automation is separate and may be written when requested.
- Simplifying a command sequence means separating its steps, not deleting necessary commands or replacing terminal downloads with browser instructions.
- Do not change command options, account examples, or authentication instructions based on intuition. Before proposing a correction, inspect the relevant tool/script implementation or authoritative documentation and, where possible, reproduce the exact command's behavior.
- Verify claims at the level they describe: a local build checks rendering, a browser check checks UI behavior, and a service test checks service behavior. None proves that the classroom network permits a workflow.
- If a technical concern cannot be verified, tell the instructor what is uncertain before changing the lesson around it. Do not turn uncertainty into student-facing instructions or unsupported absolutes.

## MOVE presentation, when explicitly requested

- MOVE is a presentation fork of the specified original lesson, not permission to redesign that lesson.
- Keep “MOVE edition” and “Open the original lesson.” at the top.
- Keep visible Mission, Objective, Validation, and Explain/Expand/Explore text brief and limited to the instructor's stated scenario and goals.
- Required tools and practice files contain essential tool names, copyable terminal download or installation commands instead of clickable resource links, and only explicitly requested reference commands. Keep required resource commands visible above the dropdown. They are not a second walkthrough.
- Put installation procedures, permissions, launch steps, troubleshooting, explanations, and worked solutions inside the expandable walkthrough when those belong to the original material. Do not duplicate them above it.
- Preserve the specified original walkthrough text and commands exactly. Check source equality, not merely whether the page still looks similar.
- Do not add package installations for tools already present on Kali or invent optional tool choices.
- For CyberCartographer's requested minimal fileshare reference, use only `sudo apt install miniserve` and `miniserve . -p 8080 --upload-files --mkdir`, as separate commands. Do not add Raven or alternate workflows.

## Review and publication

- Review the diff against the user's requested changes before reporting completion. Remove additions that have no basis in the request or an established requirement.
- Check download paths and relevant links. Report what was actually tested and any environment-dependent behavior left unverified.
- Keep edits local until the user authorizes publishing that scope. Approval to publish the normal lesson does not authorize publishing a later MOVE fork.
- Keep raw VM inventories, conversation notes, credentials, and temporary review artifacts out of publication.
- When the user asks for a correction, report the concrete fix. Do not substitute apologies, self-criticism, or promises for the requested work.
