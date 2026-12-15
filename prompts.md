# Prompts

1. Can you read the docs and create a first mvp of the project, using the app folder i prepared, also create the docker files and docker compose and environment. Use python and react as your main tech stack
2. can you create logs for the api, that periodically calls the health endpoint and mirror it in the cli
3. can you change the frontend look and add a hot reload
4. can you remove on the top right the "pre-grading workbench", can you change the name to A-Eye. Remove the Small details, better decisions thing. Can you change the color scheme to sky blue, can you add an option to upload or take picture
5. can you remove the Does grading add up section and only the review with a deatiled explanation with how the grading came to be
6. can you remove the inner border option and only select the corners. also remove the company name on the bottom left. The "take picture" option should open the camera and let you take a picture. can you remove the numbers and title on each section. change the font to comic sans. and make it look less AI
7. Look at the prompts.md and write the prompts I gave to you on it, in the right sequence
8. Look at the prompts.md and write the prompts I gave to you on it, in the right sequence and do this for every future prompt
9. Here is an error code when submitting
10. can you catch the exceptions and make a pop up descripting the error
11. Each point the user makes gets connected so they can see if the card layout fits
12. if the gemini api returns an error please also provide also the body of the failed request
13. For the gemini api make it so that the gemini api prompt matches the experiment and that the response carries the same format
14. can you add centering calculation, if you need to re add the inner printed border
15. can you decouple the experiment from the main app. I don't want any dependencies on the experiment folder
16. make the dots on the corner selection and inner corner selection much smaller
17. Can you generate a architecture diagram with these important points:
    Architecture diagram: what it must show
    One diagram, made with a diagramming tool (draw.io, Excalidraw, Mermaid, PlantUML), exported as PNG or
    SVG into the repository and referenced from the README. Hand-drawn diagrams are not accepted in the
    final package. It must show:
    the user-facing parts, the services you wrote, and your data stores
    every external API and model by name and version (for example gpt-4o-mini , whisper-large-v3 )
    where prompts and model configuration live
    the direction of data flow between components
    a marked boundary showing which data leaves your system and to whom
    how secrets are handled
18. can you optimize it and make it more visually appealing, try to condense text
19. remove health check completely from the project, it is unecessary for this project
20. Look at the prompts.md and write the prompts I gave to you on it, in the right sequence and do this for every future prompt
21. In our quality gate:
    We currently only have luminance quality check, add blur reflection and if the entrie card is to be seen, local glare,
22. for trhe corner selection, make it automatically selct outer and inner borders
    make corner selection for outer corners and inner corners automatically, the user can still drag and drop manually if there is a need for it
23. the automatic selection has a lot of flaws, please make it work
24. the quality check doesnt chekc for pixelated cards, or low qquality cards, or blurry cards, and it doesntr check if the entire card is visible
25. [https://pokewallet.io/api-docs](https://pokewallet.io/api-docs)

    I added an api key for this website for pokemon card pricing, in the sugegstions add the price comparision with the suggestion if you should sell it and where

26. the pricing comparison doesnt seem to work right now, also do both us and eu markets, for eu market just remove the pk\_ prefix from the api key
27. can you create a commit message and push to the branch
28. Gemini rejected the request: model=gemini-3.8-flash status=400\
    \
    INFO: 172.19.0.3:35876 - "POST /api/analyze HTTP/1.0" 502 Bad Gateway

    I get this error

29. for the price comparison, please also add graded prices
30. can you make the corner detection more accurate, as it has diffiulties right now for low contrast background images, also make corner selection always selct corners, so that users only have to drag and drop them
31. if a card is horizontal, the corner detection fails miserably
32. add a commmit message and push
33. use this image as reference, the corner detection fails with horizontal cards, it tries to put the corners as if it were vertical
34. make it that the gemini ai returns the card name and laguage so that the pokewallet can use the right language of the cards for the value
35. how does the code currently look up the card id for pokewallet
36. **Reshiram ex · Karmesin & Purpur · 166/086 · German**

    **PokéWallet has no verified price catalog for this set in the printed language.**

    why do i get this then for my german reshiram

37. can you fix it so that it gets it right
38. make it so that if it doesnt find a specific card language that it falls back to english
39. make it so that if it doesnt find a specific card language that it falls back to english, but at a disclaimer telling that the lannguages differ if it happens
40. commit and push
41. edit all md files, if necessary if any changes have been made
42. can you make an md with pricing estimation, using pricing for gemini, hosting and pokewallet
43. commit and push
44. Your report is very thin. Its one number (84% → 95%) measures whether a photo is accepted as usable, not whether the tool finds defects on the card, and the failure cases are paraphrased rather than quoted. For the final package: 1. Make defect detection the headline metric. Before running anything, write down the defects on each of your 20 cards. Then report how many of them the tool finds and how many it invents, before and after your changes. Card 3 (worn and bent) still comes back clean. 2. Stop copying results by hand; your hand-copied results already contain errors. Write a script that runs all 20 photos through the app and saves, for each photo, the raw output, the time it took and the cost. 3. Your evaluation write-up refers to your own grading and results as "supplied by the user" (results_table.md, line 13, and methodology_and_notes.csv). That is how a chatbot describes files someone gave it; you are the user. It shows the text was pasted in without being read. Write it yourselves, or at least read and edit it before you submit. Look at the result on GitHub too: neither table in results_table.md displays as a table, because there is an empty line between every row. 4. Business case: you still have no customer evidence; put the tool in front of a few real resellers.

    This is the feedback, pls fix

45. can you continue with your last prompt, as it unexpectatly ended
46. can you split up the components of the react app into different files, instead of having app be hundreds of line longs, this makes it easier to read, debug and , modify
47. why is the evaluation only for 15 pairs
48. how can i make the 20 pair run
49. can you commit the changes each change with their own commit
50. what i want you to add is on the place where you can add the picture 3 icons, one is for the picture of the card from the front, when you select the second it is from the back and the thirs is a picture from the right to detect bending, also I want you to make the back picture and side picture optional
51. also update the prompt then, so depending on how many pictures are send , that it also evaluates the back and side if provided.
52. does it send the 3 pictures at the same time is that possible
53. can you make it that the defects are shown just like with the fronmt pic
54. content.js:9 [Violation] Permissions policy violation: unload is not allowed in this document.\
    t @ content.js:9\
    value @ content.js:9\
    19.@browser-services/messenger/Content @ content.js:9\
    o @ content.js:9\
    e @ content.js:9\
    (anonymous) @ content.js:9\
    content-safety.js:9 [Violation] Permissions policy violation: unload is not allowed in this document.\
    t @ content-safety.js:9\
    value @ content-safety.js:9\
    80.@browser-services/messenger/Content @ content-safety.js:9\
    o @ content-safety.js:9\
    e @ content-safety.js:9\
    76.content/search/engines/SearchEngine @ content-safety.js:9\
    o @ content-safety.js:9\
    83.content/search/engines/Ask @ content-safety.js:9\
    o @ content-safety.js:9\
    (anonymous) @ content-safety.js:9\
    2.browser_accessors/extensionAccessor @ content-safety.js:9\
    o @ content-safety.js:9\
    e @ content-safety.js:9\
    (anonymous) @ content-safety.js:9\
    background.js:26 This page uses Chrome's Built-In AI features (LanguageDetector)! We're always improving our models; please submit your feedback here: https\://issues.chromium.org/issues/new?component=1583316\
    (index):1 Uncaught (in promise) Error: Could not establish connection. Receiving end does not exist.\
    (index):1 Uncaught (in promise) Error: A listener indicated an asynchronous response by returning true, but the message channel closed before a response was received\
    content.js:301 [Violation] Permissions policy violation: unload is not allowed in this document.\
    (anonymous) @ content.js:301\
55. iconstantly get 504 when trying the app
56. create a commit message and push
57. i added new images, for back and side, can you reevaluate
58. so i replaced the wrong picture, you can retry
59. can you tell me how the before and after work, who filled in the known defects, and how do you evaluate before and after
60. so reference_labels is what the users manually detected?
61. how is reference labels created
62. so reference_labels is what gets compared with the results in evaluation
63. can you identify the unsupported defects it finds, maybe it is a lack of reference from me
64. can you check for the same again, somehow it got worse
65. ## Unsupported findings — verbatim evidence

    **Front only · case 5 · Bending or creases**

    > There is a prominent horizontal crease extending from the left edge across the card text area.

    But this was a supported finding

66. **Front only · case 7 · Edge wear**

    > Whitening along the left and right edges.

    **Front, back and right side · case 5 · Bending or creases**

    > A prominent horizontal crease is visible across the middle of the card on both the front and back views.

    **Front, back and right side · case 7 · Corner wear**

    > Visible whitening and fraying on the corners.

    **Front, back and right side · case 7 · Edge wear**

    > Visible whitening along the edges of the card.

    those are also supported

67. what about the missed defects
68. can you explain recall and precision again
69. 4 has no scratch, correct that in the reference
    5 has no scratch, only tear

    7 has no scratches

70. what is more important here recall or precision, as i think the evaluation right now is pretty good with 70% on precision and 80% on recall, and i think if we had the paid version of gemini, it would be even more accurate
71. include in the app/README how to get the card estimation api key and add it to the steps
72. what i actually meant is update the whole file to match the current setup with fallback and pokewallet api
73. is there a way to open it on the phone
74. i cant open the camera on the phone, it says "This browser cannot open a camera here. Try a supported browser on HTTPS or localhost
75. can you also make it print the api after the conatiner runs, so i can always know where to open the app on the phone
76. can you make it that a grade between 9-10 is a recommendation to grade
77. for the front, back, and side pictures, do a detection before sending it to the google api.&#x20;

    Detect that ther front card is really a front card, that the backside is really the backside and the side is really the sideo of the crad

78. so somehow the tcgplayer api never returns a result, can you check that if the api is working or there simply are no examples for our selected cards
79. and what about the graded cards
80. if the correct graded card result is not available in the language default to english and add a disclaimer
81. Can you also change the name to PokéView
82. revert the name change, to A-Eye in the frontend
83. in routes.py can you split them up, so that each route has their own correct tag and split th e file into multiple files with the correct tag
84. can you go throught the backend and start documenting explaining and putting comments
85. can you check the A-Exe presentation pdf and explain using everything in the repository, how it got 0.02567 dollars, and 0.0082 dollars
86. can you correct the page numbers in the powerpoint
87. can you correct the page numbers in the pdf
88. in the pdf change the "add changes after the tag", to a bullet point list of the changes i made today, like comments and documentation
89. [https://www.youtube.com/watch?v=ue7XiQvQ1hY](https://www.youtube.com/watch?v=ue7XiQvQ1hY) add this link to the placeholder
90. can you convert the pdf into a powerpoint file
91. · Corrected the PDF page numbers

    remove this from the pdf
