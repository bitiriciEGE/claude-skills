# J-cut and L-cut

Choose the goal. Use J to create expectation by letting the new place be heard first, and L to finish the previous thought over the new picture. Use a straight cut for a new section, a hard contrast, private information, two speakers overlapping or too little audio margin. Not every boundary needs one. When filming, leave a clean margin on both sides of the action.

## Filmed clips

A and B must be clips with sound, the same resolution, pixel ratio, orientation and constant frame rate, and aligned starts. Keep the margin from the original source before you cut. Give the visible end of A and the visible start of B in seconds and the shift in milliseconds. Run the sample plan from the skill folder:

~~~powershell
python -B scripts/jl.py A.mp4 B.mp4 transition.mp4 --a 4.5 --b 1.2 --tip J --ms 300 --plan
~~~

In the J example the sound of B starts at 0.9 s in the source and at 4.2 s in the output. With L, the sound of A runs until 4.8 s and the sound of B enters from its 1.5 s position. The picture changes at 4.5 s in both cases. Both audio boundaries move by the same amount. Without --plan an MP4 is produced. If the source formats do not match, first align them with the FFmpeg guide. If the clips have multichannel sound, prepare the intended stream first; this command takes the first audio and video stream.

Say which word, ambience or music it carries. Start with 200–400 ms and adjust by ear. Check that the sound that extends from A or enters early from B contains no private information, wrong take or double dialogue. If lips are visible, pair them only with the synchronous sound of that speaker. Align the new audio line again for the speech. Do not tie subtitles to the picture cut. Report audio cuts and source times separately: the plain EDL of kes.py does not hold these two independent cuts, so add the output of --plan to the edit list.

## Produced from scratch

With a single narration, choose the visual scene boundary at a suitable pause or conjunction without moving the words. If the new sentence starts first it is a J; if the previous sentence finishes over the new visual it is an L. Do not move a concrete action away from its emphasis. Do not touch a scene whose timing is locked. Use the separate ambient sound below if needed.

In a konusarak-video-uretme job folder the array `kopru.json` is optional. Each `hedef` (target) is the real ID of the scene after the transition. Do not add a bridge to the first scene or a second bridge to the same boundary.

~~~json
[{"hedef":"s02","tip":"J","ms":200,"wav":"kayma.wav","ses":0.08},
 {"hedef":"s03","tip":"L","ms":250,"wav":"ding.wav","ses":0.09}]
~~~

The J sound starts 200 ms before the boundary; the L sound ends 250 ms after it. The whole WAV is played. Put a licensed PCM WAV file with soft edges into the job's `kopru/` folder and use a short ASCII file name; otherwise the built-in foley names apply. The file must be longer than the margin and fit inside the two neighbouring scenes. Do not trigger the same sound again in foley.json. `ses` is the direct channel gain. kur.py keeps the times of the main narration and the subtitles. Check both sides of the boundary with the picture and with the sound alone. If the effect masks speech, lower or remove it.

Example: when data is transferred, the fan of the next machine can be heard while the file is still on its way. The confirmation sound goes on briefly from the result screen into the time the user has gained. Diagram and app use the same two colours.
