# Image prompts for Spear Line ads

One prompt that makes 400 candid, real-looking photographs for posters, flyers, posts and videos.

## How to use it

1. Open `SPEAR-LINE-IMAGE-PROMPT.txt`, copy all of it and paste it into a new ChatGPT chat with image generation on.
2. ChatGPT starts at SL-001 and works down the list. When it stops, type `next`.
3. If a picture is wrong, type `again 045`. For a second version of a good one, type `take two 045`. To jump ahead, type `from 120`.
4. Save the images and put them in `incoming/`, or send them in the chat or through Google Drive. File names don't matter.

ChatGPT has a usage limit, so 400 images will take several sessions. After a break, open the same chat and type `next`. If the chat gets slow or forgets the style, start a new one with the matching file from `parts/`. Each part is complete on its own; attach the twelve cast pictures (SL-001 to SL-012) so the faces stay the same.

## What is in it

| Section | Shots | Good for |
| --- | --- | --- |
| A The cast | SL-001 to SL-012 | Twelve invented people who return across the campaign |
| B The call | SL-013 to SL-052 | The main idea: one person, one phone, one need |
| C Cut-outs | SL-053 to SL-068 | People on green, to place over other pictures and in videos |
| D Building materials | SL-069 to SL-094 | Division 01 |
| E Motors | SL-095 to SL-122 | Division 02 |
| F Food and beverages | SL-123 to SL-150 | Division 03 |
| G Logistics | SL-151 to SL-180 | Transport and freight |
| H Fitness | SL-181 to SL-202 | Division 04 |
| I Real estate | SL-203 to SL-226 | Division 05 |
| J Leisure and hospitality | SL-227 to SL-244 | Division 06. No alcohol, because the Bar's menu is undecided |
| K Money and small business | SL-245 to SL-264 | Division 07 |
| L Digital services | SL-265 to SL-274 | Digital services |
| M Hands and small things | SL-275 to SL-296 | Quick cuts in videos |
| N Places without people | SL-297 to SL-332 | Backgrounds for headlines and phone numbers |
| P Eight short stories | SL-333 to SL-372 | Five frames each, ready to cut into a short ad |
| Q Before and after | SL-373 to SL-388 | Matching pairs that dissolve into each other |
| R Faces | SL-389 to SL-400 | Half-second cuts |

294 are 9:16 for videos and statuses, 43 are 4:5 for posts and flyers, and 63 are 3:2 for banners.

## Why they are written this way

The photos already on the site are nearly all wide, golden-hour shots of men at work. These fill the gaps: upright frames, faces, women as customers and owners, callers, noon and rain and tube light, close hands, and empty places for text. The upright shots leave the top and bottom calm for the wordmark and the number.

The rules inside the prompt match the rest of the brand: no logos, no readable text, no number plates, no real people, no alcohol, and nothing that claims stock or results. The images are illustrations, so ads that use them keep the "Illustrative images" line.

## Changing the list

Edit `src/rules.txt` or `src/shots-*.txt`, then run `node src/build.mjs`. It renumbers the shots, checks for repeats and brand names, and rewrites the prompt, the parts and `shots.json`.
