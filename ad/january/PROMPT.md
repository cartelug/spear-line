Finish the Spear Line ads on this PC and build the full January 2027 pack. All 400 pictures are generated. They are in one ZIP (about 980 MB) in the folder "dpsealrien" on my Desktop. If the Desktop is synced, look in OneDrive\Desktop too. Go extremely deep. I want as many excellent posters, video ads, posts and statuses as possible. Work through to the end. Do not stop at a plan.

START
1. Get the project. Use my copy of the repo cartelug/spear-line if it is on this PC and leave any unsaved work in it alone. Otherwise run:
   git clone --depth 1 -b claude/happy-brahmagupta-dippvw https://github.com/cartelug/spear-line
   Work from the latest claude/happy-brahmagupta-dippvw on a new branch called january-2027.
2. Read ad/january/BRIEF.md, ad/january/plan.json, DESIGN.md, ad/print/README.md and ad/name-it/README.md. The brief has the ideas, film timings, words and rules. plan.json has all 31 days, the film scripts and the picture numbers.
3. Unzip into a new folder beside the ZIP. Never change or delete the ZIP. Keep the 400 originals out of git. Commit only the resized pictures you use.
4. Make contact sheets and look at every picture. Match each one to ad/image-prompts/shots.json by what it shows, because file names may not have the numbers. Save the result as ad/january/picks.json. Skip pictures with bad hands or faces, garbled writing, real brands or alcohol.
5. Check for Node, ffmpeg, Python, uv and Playwright with Chromium. Tell me before you install anything that is missing. Use the graphics card for enlarging and encoding if there is one.

MAKE, IN THIS ORDER
A. The big film, "Inside the number": 60 s, 1080x1920, 60 fps, one camera move that never cuts. The number is built from my 400 pictures, the camera falls inside it through nine worlds, then pulls back out to the number. Also 30 s, 15 s, 6 s and a WhatsApp version under 16 MB.
B. 31 daily posts (1080x1350) and 31 daily statuses (1080x1920).
C. 8 story films (15 s), 8 before-and-after films (8 s), 9 division films (12 s) and 31 daily films (8 s).
D. 12 A3 posters, a 2027 wall calendar, a January calendar, a campaign A5 flyer, 12 WhatsApp stickers and the covers.
E. Swap the best new pictures into the posters and flyers in ad/print, only where they beat the old ones.
F. POSTING.md: what to post each day in January, with a short caption for each.

RULES THAT NEVER BEND
- Company first: the Spear Line logo is on the first frame of every film and at the top of every design. Never redraw or stretch it.
- +256 708 735 878 is huge and easy to read. In the big film it holds for the first 6 seconds and at least the last 8.
- Smooth: eased moves, real depth and motion blur. No jumps, no strobing, no slideshow look, no template look.
- No promises about delivery times, prices, stock, loans or results. No invented reviews. No copied WhatsApp or phone screens. The Bar "opens in 2027", with no alcohol shown.
- Do not use the Joh Ayom founder portraits.
- Music must be licensed for online ads. Write the source in CREDITS.md and never commit the music file.
- Small print where there is a picture: "Illustrative image. Scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited."

QUALITY
- Before rendering any film in full, make a contact sheet and a short test clip, look at them, name the three worst problems, fix them, and repeat at least three times. Check everything at phone size.
- Check every finished file: right size and length, sound level, no black or frozen frames, no cut-off words, and every QR code opens WhatsApp to +256 708 735 878.
- Build templates and render in batches, so the daily pieces come from plan.json. Do not overload the PC.

KEEP ME POSTED
- Put all finished files in a folder called "Spear Line January" on my Desktop, sorted into Films, Daily, Posters, Print and Stickers.
- Show me the big film first, then carry on with the rest without waiting for me.
- After each lettered part, commit, push january-2027 and update ad/january/STATUS.md, so a new chat can carry on if we hit a usage limit. Do not open a pull request.
- At the end, tell me what is finished, what is not, and what you would improve.
