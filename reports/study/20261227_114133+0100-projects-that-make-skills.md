# Study of 190 projects that turn material into skills (TRDD-A00W74ZD)

How it was done. Every repository was pinned to a commit (2026-12-23), scanned for malware and injections before a model read it (241 hits, none an attack), and never run. A free model read a selection of files of each, with a description of the forger, and listed ideas that the forger lacks. The main agent read the titles of all 1,381 ideas, 30 of them in full, and the source lines of the seven that were adopted.

So this is a broad look, not a full reading: large repositories were read in part, and ideas that the free model overlooked are not here. The planned second worker for each finding was not used; the main agent checked only what it adopted.

Result: 186 studied, of which 20 share over 30% of their files with another repository of the list; 4 empty.

## What the forger already does

Many ideas exist here already: exact quotes checked by script, a licence mode for each source, an injection gate, invisible characters taken out, limits for archives, resumable state in files, content hashes, an exam against a baseline with two blind graders and control answers, near misses for triggers, a token ceiling, an audit report.

## Adopted

| Idea | Source and licence | In the forger |
|---|---|---|
| Look at the first bytes of a file with a wrong ending | sear0716/BookToSkill, MIT | 238f660 |
| Files attached to a PDF are material too (here: named in a note) | zuwasi/training-for-marita, MIT | 238f660 |
| An exam that is too easy proves nothing (here: the baseline leaves no room) | vibe-researcher/skill-anything, Apache-2.0 | 8906fe8 |
| Say how much rests on a few sources | rafcip/lore, CC-BY-4.0 | 8906fe8 |
| Most important text first, because a compaction cuts the end | Kaiqgs/website-to-skill, MIT | a8f83dd |
| Beside each prohibition what to do instead | LpcPaul/skill-auditor, no licence: idea only | a8f83dd |
| Read llms.txt before crawling | asale-ai/anything-to-skill, Apache-2.0 | a8f83dd |

All were written anew; no code or text was copied. The commit of each source stands in the table below. The need for titles in plain text files (6a4dacb) was found while an idea about texts without headings was checked.

## Not adopted, and why

- Adding sources to a finished expert, and a check whether its sources changed (many projects): the largest gap found. A run can take new sources, but nothing watches the old ones. Correction of 2026-12-27, after this report: a small answer to it, `expert-forge changed`, is in 0.5.0 after all (TRDD-Y5HUMDX0).
- Video and audio: subtitles are read; the rest needs heavy tools.
- Export to other assistants, MCP servers, a query tool: the goal is a Claude Code plugin.
- Leaving out what the model already knows: it needs a model call for each statement. The new note of the exam points at the same problem.
- Asking graders whether they recognised a side: a self-report. The forger refuses answers whose words show it.
- Folding Kangxi radicals of broken PDF fonts: comparisons use NFKC already.
- Learning from later use: the plugin should send nothing home.

## Every repository

| Repository | Commit | Licence (GitHub) | Result |
|---|---|---|---|
| 2233admin/cli2skill | 3e967c968f4c | MIT | studied: 14 files, 13611 tokens, 0 files left out; 7 ideas |
| 26s5k7yty4-boop/business-skill-factory | f8fe55236cba | MIT | studied: 20 files, 12325 tokens, 0 files left out; 8 ideas |
| 47thtechcorner/RayCodes_BookToSkill | f876ec5b0f2b | none | studied: 3 files, 3853 tokens, 0 files left out; 5 ideas |
| Aaditya-Shivaa/RayCodes_BookToSkill | da5eac05fd95 | none | studied: 3 files, 4313 tokens, 0 files left out; 3 ideas |
| aairom/book-to-skill-test | 539d1cb73742 | none | studied: 19 files, 20871 tokens, 1 files left out; 5 ideas |
| AbinashBalaraman/repo-to-skill | b75df2a9285a | MIT | studied: 19 files, 22464 tokens, 67 files left out; 8 ideas |
| agentii-ai/DocMeld | f2689bc0cd10 | none | studied: 10 files, 22498 tokens, 151 files left out; 8 ideas |
| aigitcode-beep/VideotoSkill | - | none | empty, or nothing but a licence or a short README |
| alirezarezvani/claude-code-skill-factory | ba18b3170354 | MIT | studied: 7 files, 22491 tokens, 279 files left out; 8 ideas |
| Allmight-456/SkillForge | 642911dae38a | none | studied: 5 files, 18567 tokens, 0 files left out; 7 ideas |
| anandprivate06/docs-to-skills | d9aeb7f17707 | Apache-2.0 | studied: 24 files, 22397 tokens, 26 files left out; 7 ideas |
| AndersonPaulinoDev/video-to-skill | ab8a63f2013b | MIT | studied: 29 files, 22499 tokens, 26 files left out; 8 ideas |
| andrewstellman/quality-playbook | 4f0d6faf0747 | Apache-2.0 | studied: 9 files, 22497 tokens, 1757 files left out; 8 ideas |
| angelrosariobv-cpu/skill-de-videos-a-skills | e87fbfce8049 | none | studied: 3 files, 1762 tokens, 0 files left out; 6 ideas |
| apple-ouyang/book-to-skill | a24960ac89a3 | MIT | studied: 11 files, 22104 tokens, 5 files left out; 8 ideas |
| ariel-lee-1023/Books-to-Skill-Refs | 649d2698773e | MIT | studied: 5 files, 22496 tokens, 65 files left out; 8 ideas |
| arpbusiness7-coder/video-to-skill | a529e2ca11e2 | none | studied: 8 files, 21555 tokens, 3 files left out; 8 ideas |
| asale-ai/anything-to-skill | f03d157502c4 | Apache-2.0 | studied: 13 files, 22361 tokens, 27 files left out; 8 ideas |
| Atange2023/book-to-skill-factory | 115f9f331ffa | MIT | studied: 2 files, 2393 tokens, 0 files left out; 8 ideas |
| awesome-edu/video-to-skill | aeb941f46ae0 | MIT | studied: 10 files, 15708 tokens, 0 files left out; 6 ideas |
| az9713/books-to-skills | 10a2966959ac | none | studied: 9 files, 14914 tokens, 0 files left out; 5 ideas |
| beckshu/book-to-skill | f8998d7cd3a1 | none | studied, over 30% of its files also in fishtvlvoe/skill-book-to-skill: 16 files, 21665 tokens, 4 files left out; 8 ideas |
| Betswish/meta-skill-generator | b4444366ca5e | MIT | studied: 2 files, 2295 tokens, 0 files left out; 8 ideas |
| blashira/book-to-skill | 903d102fe8f6 | MIT | studied, over 30% of its files also in qydxyx/book-to-skill: 20 files, 22306 tokens, 41 files left out; 8 ideas |
| bobolzz-007/book-to-skill | 3e6038a265ba | none | studied: 3 files, 2805 tokens, 0 files left out; 6 ideas |
| bogsdav/repo-to-skill | 4d7af23b6ee2 | MIT | studied: 2 files, 1895 tokens, 0 files left out; 8 ideas |
| bonashen/openapi-to-skills | f6ecf86beb97 | none | studied: 10 files, 20189 tokens, 0 files left out; 8 ideas |
| bradcerb/knowledge-intake-skills | fbbf81a4ff8e | MIT | studied: 21 files, 21311 tokens, 2 files left out; 8 ideas |
| brenoepics/video-to-skill | 0343cb4a0780 | MIT | studied: 13 files, 22482 tokens, 263 files left out; 8 ideas |
| calflint/vid-to-skill | b5026dfa8e79 | Apache-2.0 | studied: 7 files, 22198 tokens, 18 files left out; 8 ideas |
| caojin111/everything-to-skill | b19c384072b7 | MIT | studied: 23 files, 22481 tokens, 37 files left out; 8 ideas |
| celinehou1982-tech/book-to-skill | 94e6807685a6 | none | studied: 1 files, 2210 tokens, 0 files left out; 8 ideas |
| ChandanaJagath/repo-to-skill | 481613aa7581 | MIT | studied: 13 files, 7705 tokens, 0 files left out; 8 ideas |
| ChangfengHU/auto-api-to-skill-cli | 9be7e4117234 | none | studied: 3 files, 11832 tokens, 0 files left out; 8 ideas |
| clanker25/book-to-skill | 8058a787a9c0 | MIT | studied, over 30% of its files also in virgiliojr94/book-to-skill: 16 files, 22303 tokens, 41 files left out; 8 ideas |
| CN-big-cabbage/github-skill-distiller | 1f506a94784e | MIT | studied: 33 files, 22420 tokens, 36 files left out; 8 ideas |
| colderice/profit-lab-skill-builder | 7407f25dffe3 | none | studied: 10 files, 15021 tokens, 0 files left out; 7 ideas |
| ConanXu-math/ai4math-paper-skills | 62281cbcd19e | MIT | studied, over 30% of its files also in VeryMath/AI4Math-Paper-Reading: 36 files, 21906 tokens, 7 files left out; 8 ideas |
| ConanXu-math/paper-to-skill-extractor | f95fea53553c | MIT | studied, over 30% of its files also in ConanXu-math/ai4math-paper-skills: 10 files, 5612 tokens, 0 files left out; 6 ideas |
| costrict-plugins-repo/github-trending-book-to-skill | c329e0ef09f7 | NOASSERTION | studied: 13 files, 22325 tokens, 18 files left out; 8 ideas |
| cslsolow/SkillForge | 0ac86ab21f05 | MIT | studied: 19 files, 22475 tokens, 49 files left out; 8 ideas |
| dabdillah/prompts-to-skills-agents | 2e60c8a083c8 | Apache-2.0 | empty, or nothing but a licence or a short README |
| danil-labs/agent-creator | e2b045d76600 | none | studied: 26 files, 22418 tokens, 51 files left out; 8 ideas |
| dariovr1/fvts | 3d0ab52e8062 | MIT | studied: 29 files, 20321 tokens, 0 files left out; 8 ideas |
| DaronVee/ccgg-skills-factory | 47f4ac056ebd | MIT | studied: 5 files, 22261 tokens, 24 files left out; 8 ideas |
| DreamNet-Code-Studio/dreamnet-hermes-skills | cf212f4c25fc | MIT | studied: 5 files, 2275 tokens, 0 files left out; 7 ideas |
| Drkindhermit0618/video-to-skill | e0e81cf70b6e | MIT | studied: 14 files, 15149 tokens, 0 files left out; 8 ideas |
| ecological-codes/safe-skill-creator | 5859ccfa84e4 | GPL-3.0 | studied: 5 files, 6090 tokens, 0 files left out; 7 ideas |
| employeesavingsplanmelagra893/SkillAnything | 0800ecb16b6a | MIT | studied: 13 files, 22125 tokens, 21 files left out; 8 ideas |
| ETfromthemoon/video-to-skill-engine | 1abc6365965f | MIT | studied: 18 files, 22385 tokens, 68 files left out; 8 ideas |
| familievlieland96-pixel/video-to-skill | 37b2ea36edd2 | none | studied: 4 files, 8851 tokens, 0 files left out; 6 ideas |
| fbadanouy/skill-smith | 4c21f0be1d18 | none | studied: 16 files, 22027 tokens, 5 files left out; 8 ideas |
| fco-gt/api-to-skills | c16e693d0aa1 | MIT | studied: 19 files, 11659 tokens, 0 files left out; 4 ideas |
| feebsssz/book-to-skill | 8afa49b7b112 | MIT | studied, over 30% of its files also in radawaysp/codex-book-to-skill: 4 files, 14874 tokens, 0 files left out; 8 ideas |
| FireJason-404/paper-to-skill | 48b4ce659d2b | none | studied, over 30% of its files also in igeng/paper-to-skill: 15 files, 16025 tokens, 0 files left out; 5 ideas |
| fishtvlvoe/skill-book-to-skill | f743affeb4b2 | MIT | studied, over 30% of its files also in pyojeonglim/book-to-skill-ko: 13 files, 22342 tokens, 19 files left out; 8 ideas |
| fuleinist/video-to-skill | 76220a4ba731 | MIT | studied: 4 files, 18862 tokens, 0 files left out; 8 ideas |
| fxfboy/apidoc-to-skill | a242d76c5b28 | none | studied: 5 files, 5386 tokens, 0 files left out; 5 ideas |
| gabriel-f-santos/gen-skill | 78d3aba9db48 | MIT | studied: 13 files, 15316 tokens, 0 files left out; 8 ideas |
| gaoguo/pg-skill-forge | 51a6456e7803 | MIT | studied: 24 files, 22402 tokens, 11 files left out; 8 ideas |
| Gemi-Team/video-to-skill | f2e2819cab7c | MIT | studied: 14 files, 22362 tokens, 5 files left out; 8 ideas |
| GeoLab-org/source-to-skill | 76797c245545 | MIT | studied: 34 files, 22478 tokens, 20 files left out; 8 ideas |
| GetCassis/ontology-skills | c2e54b80459e | MIT | studied: 20 files, 22171 tokens, 26 files left out; 8 ideas |
| Gitcatmeoww/skill-forge | 5eb00eea325b | MIT | studied: 5 files, 8974 tokens, 0 files left out; 7 ideas |
| guipi888/content-distiller | e53f36a6c261 | MIT | studied, over 30% of its files also in guipi888/workbuddy-book-to-skills: 6 files, 10985 tokens, 0 files left out; 8 ideas |
| guipi888/skill-factory | 0a991455f195 | MIT | studied, over 30% of its files also in muhammadsami987123/SkillForge-AI: 7 files, 8496 tokens, 0 files left out; 6 ideas |
| guipi888/workbuddy-book-to-skills | cc8c9810905a | MIT | studied, over 30% of its files also in guipi888/content-distiller: 4 files, 4619 tokens, 0 files left out; 6 ideas |
| HA7CH/book-to-skill | 2fcc6487ba78 | none | studied: 9 files, 5614 tokens, 0 files left out; 8 ideas |
| Hadil-Ben-Abdallah/devto-profile-scraper | c6f62f492fc7 | none | studied: 3 files, 3092 tokens, 0 files left out; 8 ideas |
| Hammaarn/skill-forge | a90c0c5e69b0 | MIT | studied: 4 files, 5662 tokens, 0 files left out; 6 ideas |
| hammasbuilds/book-to-skill | 5bb0f6a5b193 | MIT | studied: 15 files, 22432 tokens, 52 files left out; 8 ideas |
| HarryBurd33/skill-forge | 14da8400f10b | MIT | studied: 25 files, 22488 tokens, 76 files left out; 8 ideas |
| HelloThisWorld/agent-skill-forge | 20f62f444bb6 | none | studied: 19 files, 22373 tokens, 40 files left out; 8 ideas |
| hgolshan/Engineering-AI-Profile-Skill-Builder | efa7abbbc7d9 | MIT | studied: 7 files, 22235 tokens, 1 files left out; 7 ideas |
| Hhhkarimi/repo2skill | 4c70f7ca2b9e | MIT | studied: 23 files, 22299 tokens, 3 files left out; 8 ideas |
| hstove/openapi-to-skill | aec0a56f2afc | none | studied: 16 files, 10061 tokens, 0 files left out; 5 ideas |
| huangzesen/book-to-skill-distillation | 8ef33e78f181 | MIT | studied, over 30% of its files also in runyuan-wang/book-to-skill-distillation: 18 files, 5702 tokens, 0 files left out; 8 ideas |
| iamzhangg/repo-to-skill | dc007b43143d | MIT | studied: 6 files, 1887 tokens, 0 files left out; 5 ideas |
| igeng/paper-to-skill | 655cca587344 | none | studied: 14 files, 22420 tokens, 21 files left out; 8 ideas |
| jalaalrd/video-to-skill | 34e192f0561e | none | studied: 2 files, 5815 tokens, 0 files left out; 8 ideas |
| janetariachen-netizen/book-to-skill | b740a40b8907 | NOASSERTION | studied: 14 files, 22313 tokens, 0 files left out; 8 ideas |
| javainthinking/video-to-skill | df95087fd108 | none | studied: 6 files, 7830 tokens, 0 files left out; 8 ideas |
| jeness/session-to-skill | 16b94dec3edc | MIT | studied: 3 files, 2591 tokens, 0 files left out; 6 ideas |
| jiaxinmmhh/book-to-skill | 394c10fdce25 | MIT | studied: 5 files, 4988 tokens, 0 files left out; 8 ideas |
| jkitchin/crucible | 2d4e1b26a077 | MIT | studied: 13 files, 22002 tokens, 55 files left out; 8 ideas |
| Kaiqgs/website-to-skill | aaaed1ea4386 | MIT | studied: 22 files, 17150 tokens, 0 files left out; 8 ideas |
| kamalpaad/docs-to-skill | 6d8ee514aa02 | none | studied: 5 files, 4181 tokens, 0 files left out; 6 ideas |
| kangarooking/cangjie-skill | 9ebc23b8733e | MIT | studied: 8 files, 22482 tokens, 281 files left out; 8 ideas |
| kasimmj/claude-code-skills-factory | 06fae3d39373 | NOASSERTION | studied: 1 files, 1299 tokens, 0 files left out; 5 ideas |
| kayo-isle69/video-to-skill | dff06caeeacb | MIT | studied: 4 files, 4914 tokens, 0 files left out; 4 ideas |
| killerfirst/math-textbook-to-skill | de78e5af3496 | MIT | studied: 21 files, 14796 tokens, 0 files left out; 8 ideas |
| kowalcg/skills | b19aa38bf8c0 | MIT | studied: 9 files, 20557 tokens, 0 files left out; 7 ideas |
| Krenlis/source-to-skill-distiller | 5f4c56ec5c1f | NOASSERTION | studied: 22 files, 21339 tokens, 2 files left out; 8 ideas |
| LabLaunchPad/book-to-skills | e7f344902a57 | none | studied: 17 files, 22349 tokens, 5 files left out; 8 ideas |
| laizhihui874-cmd/source-to-skills | bd98e5b2d51a | AGPL-3.0 | studied: 18 files, 20158 tokens, 2 files left out; 8 ideas |
| lajark/evidence-first-book-to-skill-compiler | 137fed4e8cc9 | NOASSERTION | studied: 20 files, 22496 tokens, 275 files left out; 8 ideas |
| lanekingkong/AutoSkillForge | ca54cd4681c9 | MIT | studied: 18 files, 22457 tokens, 10 files left out; 7 ideas |
| LeoGoat2004/tech-to-skill | 46088444e9d7 | none | studied: 5 files, 8883 tokens, 0 files left out; 8 ideas |
| lijiani1023/book-to-skill | 4719c8d6bd65 | none | studied: 3 files, 1550 tokens, 0 files left out; 5 ideas |
| lirazgershon148/conversation-to-skill-generator | d871bf4965db | MIT | studied: 8 files, 22209 tokens, 3 files left out; 8 ideas |
| liuhaolong16/skill-forge | 95bca46e8f26 | MIT | studied: 25 files, 22322 tokens, 18 files left out; 8 ideas |
| longcipher/omni-skill | e41e028b22c4 | none | studied: 7 files, 22462 tokens, 25 files left out; 7 ideas |
| louiswang524/repo-to-skill | 6a05536d5e60 | none | studied: 2 files, 3973 tokens, 0 files left out; 8 ideas |
| LpcPaul/skill-auditor | ca76ca3f1392 | none | studied: 10 files, 16942 tokens, 0 files left out; 8 ideas |
| luckylykkk/papers-to-skill | de3b835a91c7 | MIT | studied: 12 files, 22209 tokens, 13 files left out; 8 ideas |
| Lum1104/video-to-skill | 928edaa1ddaf | MIT | studied: 9 files, 22449 tokens, 102 files left out; 8 ideas |
| lunalimadev-sketch/ultra-book-to-skill | 6d91fa7157c0 | MIT | studied, over 30% of its files also in sashascorner/sashas-book-to-skill: 17 files, 22355 tokens, 22 files left out; 8 ideas |
| lzffelix/prompt-guard | 4df29c61f054 | MIT | studied: 15 files, 22298 tokens, 26 files left out; 8 ideas |
| m2ai-st-metro/skill-forge | dca160fbe615 | none | studied: 13 files, 22479 tokens, 549 files left out; 8 ideas |
| mahip-kakan/source-to-skill | 541a8bed99fe | MIT | studied: 3 files, 1084 tokens, 0 files left out; 7 ideas |
| majiabin2020/skillforge | 1270f6bba956 | MIT | studied: 7 files, 16612 tokens, 0 files left out; 7 ideas |
| maludb-ed/memory-to-skill | 2b6f2dc05f92 | MIT | studied: 4 files, 4053 tokens, 0 files left out; 8 ideas |
| mengkecoding/book-to-skill | 1b9308d1b870 | none | studied: 5 files, 5454 tokens, 0 files left out; 8 ideas |
| michaelmcker/source-to-skill | 8400bff36141 | MIT | studied: 5 files, 1978 tokens, 0 files left out; 6 ideas |
| michalstrnadel/source-to-skill | 9b6c741f3675 | MIT | studied: 15 files, 22498 tokens, 179 files left out; 8 ideas |
| mikerrr/articles-to-skills | 2f531e2a0c16 | none | studied: 7 files, 18230 tokens, 0 files left out; 8 ideas |
| miownag/mcp-to-skills | ecaad91039a3 | none | studied: 15 files, 10433 tokens, 0 files left out; 5 ideas |
| mmlong818/skillforge | 3bd2a897c505 | NOASSERTION | studied: 21 files, 22494 tokens, 68 files left out; 8 ideas |
| muhammadsami987123/SkillForge-AI | d6392f2443b5 | MIT | studied: 15 files, 22433 tokens, 79 files left out; 8 ideas |
| mustafa3252/from-book-to-skill | 28cb718a45be | MIT | studied: 8 files, 22482 tokens, 58 files left out; 8 ideas |
| muyuhill/100books-to-skills | 9ca4ff0ac1eb | MIT | studied: 13 files, 22314 tokens, 18 files left out; 7 ideas |
| MWest2020/skill-forge | 1abc4a747f9b | MIT | studied: 7 files, 22483 tokens, 319 files left out; 8 ideas |
| myaccount-hash/toolkit-smith-meta-skill | cddd1f20d5ed | MIT | studied: 3 files, 8782 tokens, 0 files left out; 8 ideas |
| Myst4ke/mcp-to-skills-converter | 18ece0efda4e | MIT | studied: 16 files, 22410 tokens, 34 files left out; 8 ideas |
| neutree-ai/openapi-to-skills | dd3bedcab932 | Apache-2.0 | studied: 73 files, 22339 tokens, 15 files left out; 8 ideas |
| NHTanvir/docs-to-skill | b338c9250d91 | MIT | studied: 21 files, 22219 tokens, 2 files left out; 8 ideas |
| Nick-JuRan/Patent-book-to-skill | 65b3de077caa | none | studied: 5 files, 22454 tokens, 61 files left out; 8 ideas |
| noahnan-max/book-to-skill | 96e8bb5d31b3 | none | studied: 7 files, 6725 tokens, 0 files left out; 8 ideas |
| normix93/docs-to-skills | 408dacc49822 | MIT | studied: 19 files, 10401 tokens, 0 files left out; 8 ideas |
| ObunagaLabs/book-to-skill | a3d2d5bd4045 | MIT | studied, over 30% of its files also in sear0716/BookToSkill: 17 files, 21750 tokens, 1 files left out; 8 ideas |
| olegedly/distill-person-skill | ea4b9abfe0e6 | MIT | studied: 8 files, 22434 tokens, 112 files left out; 8 ideas |
| OrrrGE/cos-topconf-skill | 146f89916b6f | MIT | studied: 11 files, 22307 tokens, 6 files left out; 8 ideas |
| OudexSA/skillveriq | ebab8dfbbe4e | MIT | studied: 23 files, 22483 tokens, 18 files left out; 8 ideas |
| Oxidoo/Video2Skill | c48dd3044a12 | none | studied: 27 files, 22476 tokens, 15 files left out; 8 ideas |
| oyedelemartins480-lab/skill-repo-to-skill | 8124d2cec8af | none | studied: 2 files, 260 tokens, 0 files left out; 2 ideas |
| PAPAG01/book-to-skill | fb07ab2cd9ce | none | empty, or nothing but a licence or a short README |
| powerlin888/api_to_skills | 9adc84b72b92 | MIT | studied: 33 files, 22497 tokens, 17 files left out; 5 ideas |
| princepal9120/skills | 861bf7b75579 | MIT | studied: 15 files, 9367 tokens, 0 files left out; 7 ideas |
| pyojeonglim/book-to-skill-ko | 2dd9edb7b38f | MIT | studied, over 30% of its files also in virgiliojr94/book-to-skill: 13 files, 22477 tokens, 47 files left out; 8 ideas |
| quinnzhang-101/Book-Scribe | 354aa081f32e | MIT | studied: 16 files, 22393 tokens, 27 files left out; 8 ideas |
| qydxyx/book-to-skill | 0d8ca95dae73 | MIT | studied, over 30% of its files also in blashira/book-to-skill: 20 files, 22497 tokens, 34 files left out; 8 ideas |
| radawaysp/codex-book-to-skill | 24897b429f0b | MIT | studied: 8 files, 20858 tokens, 0 files left out; 6 ideas |
| rafcip/lore | 4e4ca2df1d8b | CC-BY-4.0 | studied: 30 files, 17052 tokens, 0 files left out; 8 ideas |
| Razsk/SkillForge | 0c4fc2f9a9ac | GPL-3.0 | studied: 5 files, 3763 tokens, 0 files left out; 6 ideas |
| ReageMeuFilho/RawKnowledgetoSkill | fc6623f55732 | none | studied: 9 files, 22486 tokens, 287 files left out; 8 ideas |
| RinoStack/book-to-skill-2 | 6c930dca135b | none | studied: 2 files, 140 tokens, 0 files left out; 0 ideas |
| Romanescu11/hermes-skill-factory | ca38242c8f39 | none | studied: 7 files, 10231 tokens, 0 files left out; 8 ideas |
| rsaha1/video-to-skill | 9e5345ddd497 | MIT | studied: 7 files, 7946 tokens, 0 files left out; 8 ideas |
| RUFFY-369/paper-to-skill | 1acd155b160c | Apache-2.0 | studied: 31 files, 20706 tokens, 0 files left out; 7 ideas |
| runyuan-wang/book-to-skill-distillation | 117436e6e74b | NOASSERTION | studied, over 30% of its files also in huangzesen/book-to-skill-distillation: 28 files, 22465 tokens, 10 files left out; 8 ideas |
| runyuan-wang/sparse-book-to-skill-distillation | 69146cf1568e | NOASSERTION | studied: 19 files, 22453 tokens, 34 files left out; 8 ideas |
| ruota/skills_from_youtube | 22cfdd485a8a | none | studied: 2 files, 874 tokens, 0 files left out; 6 ideas |
| Sandeep-Presents/book-to-skill | - | none | empty, or nothing but a licence or a short README |
| SanHsien/book-to-skill | b97b8d8e39ec | MIT | studied: 9 files, 22494 tokens, 118 files left out; 8 ideas |
| saoudphotos/video-to-skill | 70ac647ec714 | MIT | studied: 5 files, 11458 tokens, 0 files left out; 8 ideas |
| sashascorner/sashas-book-to-skill | 2636e5d41b5c | MIT | studied, over 30% of its files also in lunalimadev-sketch/ultra-book-to-skill: 16 files, 22471 tokens, 33 files left out; 8 ideas |
| sear0716/BookToSkill | a3d2d5bd4045 | MIT | studied, over 30% of its files also in ObunagaLabs/book-to-skill: 17 files, 21750 tokens, 1 files left out; 8 ideas |
| sethikasithum/skill-generator | f1de64ea4d13 | none | studied: 11 files, 22270 tokens, 34 files left out; 8 ideas |
| shaunmarsden/book-to-skill | 9a88c3ed0ba2 | MIT | studied: 16 files, 8405 tokens, 0 files left out; 8 ideas |
| Shona-W/Book-to-Skill-2.0 | 616d4e9d4df7 | MIT | studied: 16 files, 22492 tokens, 38 files left out; 7 ideas |
| shuyhere/repo-to-skill | f4fe8c564b07 | MIT | studied: 4 files, 3666 tokens, 0 files left out; 8 ideas |
| sina09185790374-design/agent-skill-distill | bcac6ad0b76c | MIT | studied: 15 files, 10764 tokens, 0 files left out; 8 ideas |
| Songhonglei/better-skill-recorder | dc85bf22fdda | MIT | studied: 21 files, 22490 tokens, 200 files left out; 8 ideas |
| SoraKevin/Paper-2-skill | 338112bdbc2f | none | studied: 6 files, 16859 tokens, 0 files left out; 8 ideas |
| SrulyRosenblat/Book-to-skill-pipieline | 374edb6186ca | none | studied: 49 files, 22486 tokens, 89 files left out; 8 ideas |
| tars-agentic/agent-skills | fa4a3ffd34ac | none | studied: 28 files, 22428 tokens, 33 files left out; 8 ideas |
| themindscrafters/api-to-skill | 690919b2e65c | MIT | studied: 2 files, 4429 tokens, 0 files left out; 8 ideas |
| themischatzis/one-repo-to-skill-them-all | ed55aac720b1 | none | studied: 38 files, 22483 tokens, 73 files left out; 8 ideas |
| topprismdata/notebook-knowledge-distillation | 69ec7dd62ebd | NOASSERTION | studied: 10 files, 9388 tokens, 0 files left out; 8 ideas |
| UnderTale-Vertin/skill-forge | 2b8ad4ede7be | MIT | studied: 8 files, 21718 tokens, 3 files left out; 8 ideas |
| VAMFI/skill-forge | e2d71030d09b | MIT | studied: 8 files, 11866 tokens, 0 files left out; 8 ideas |
| VeryMath/AI4Math-Paper-Reading | 54aa032b4ce7 | MIT | studied: 17 files, 22399 tokens, 81 files left out; 8 ideas |
| vibe-researcher/skill-anything | 033da7b41734 | Apache-2.0 | studied: 7 files, 22430 tokens, 42 files left out; 8 ideas |
| virgiliojr94/book-to-skill | 9baabdea8d47 | MIT | studied, over 30% of its files also in pyojeonglim/book-to-skill-ko: 16 files, 22303 tokens, 41 files left out; 8 ideas |
| vugarfamiloglu/skillstudio | eea9b265a4eb | Apache-2.0 | studied: 12 files, 22477 tokens, 23 files left out; 8 ideas |
| WaseemKaluwal/skill-to-tools | 5d74f4af0947 | MIT | studied: 6 files, 10935 tokens, 0 files left out; 6 ideas |
| weitzu-com/book-to-skill | 3715015eaa8f | MIT | studied: 16 files, 21952 tokens, 4 files left out; 8 ideas |
| whchi/podcast-to-skills | 82c8f2a6400e | none | studied: 19 files, 22378 tokens, 6 files left out; 8 ideas |
| wyd071122/article-to-methodology | 1a433df4b46a | NOASSERTION | studied: 23 files, 22493 tokens, 41 files left out; 8 ideas |
| wzn1118/repo-to-skill | f047326a3761 | none | studied: 11 files, 22497 tokens, 192 files left out; 8 ideas |
| xy175/book-to-skill | 439969d25c49 | MIT | studied: 4 files, 15303 tokens, 0 files left out; 8 ideas |
| Yujiaqi-1m/skill-forge | ea0014d5bd45 | MIT | studied: 12 files, 22453 tokens, 20 files left out; 8 ideas |
| YunhaoDou/book-xray | 0fd4c9f01df1 | MIT | studied: 36 files, 15234 tokens, 0 files left out; 8 ideas |
| yuyijiong/paper-to-skill | 0b69c42136b0 | none | studied: 10 files, 17513 tokens, 1 files left out; 8 ideas |
| zhangguiping-xydt/repo-to-skill | 29edc9aa8dec | Apache-2.0 | studied: 15 files, 22468 tokens, 61 files left out; 8 ideas |
| zhaoshen39-star/skillforge | 3cead90c6b22 | MIT | studied: 7 files, 13097 tokens, 1 files left out; 8 ideas |
| zhimaAi/BookToSkill | b8499c103588 | Apache-2.0 | studied: 7 files, 22235 tokens, 4 files left out; 8 ideas |
| zjgulai/paper_to_skills | fdea7b6a952f | MIT | studied: 16 files, 22498 tokens, 2141 files left out; 8 ideas |
| zlr-zmm/github-to-skill | a4fc29484244 | none | studied: 19 files, 20148 tokens, 2 files left out; 8 ideas |
| zuwasi/training-for-marita | ab7497f9b5e6 | MIT | studied: 16 files, 21079 tokens, 5 files left out; 8 ideas |
