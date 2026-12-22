# Choosing a visual style

The [atlas](stil-atlasi.html) shows still samples of colour, typography and texture. The [catalogue](stiller.json) is the source for production.

1. Choose two recipes that suit the main action of the narration. Compare the same key moment in both compositions and take the one whose action reads better on a small screen. The user's principles and palette come first. The main style is constant; use the secondary style only when the meaning changes. Write choice and reason to stil.json in the job folder.
~~~json
{"ana":"devre","yardimci":"kesit","neden":"Follow the flow; open up the inside at the blockage."}
~~~
   (`ana` main, `yardimci` secondary, `neden` reason.)
2. kur.py creates video/assets/stil.css and stil.js from the catalogue. A new _ornek.html uses the main style. In a secondary scene, put data-stil="kesit" on .sahne. Add the same attribute explicitly in older custom scenes. If the palette clashes, set the variables locally in the .sahne rule of the job. Check contrast and safe area.
3. The object and its visible result decide the main movement. For the entry of a secondary element, use this call on the timeline after P.kur. t is the local second of the emphasis and the element must be inside .sahne. Do not override the transformation of the same object with a second animation.
~~~js
window.stilGiris(tl,root.querySelector("#s03-kanit"),t);
~~~
   `iz` opens a connection, `ayir` pulls layers apart, `yirt` opens the boundary at an angle, `perde` opens from above, `damga` presses the object down, `yuksel` brings the result up. These are secondary entries. In a circuit, for example, first close the switch, let the current travel, then light the lamp. In the editorial lens, align the detail in the photo with the vector and show the effect on the drawing; the source photo stays fixed.
4. Add events to foley.json only for visible contact or a result. t is the second in the whole edit. Click `tik`, typing `tus`, physical contact `muhur`, confirmation `ding`, moving `kayma`, wrong result `hata`. Use the sound suggested by the style if it fits the action. No two effects on one emphasis. Under speech first lower the `ses` value; if words are still masked, remove the effect. Check peak and LUFS of the final mix.
~~~json
[{"t":1.25,"tur":"tik","ses":0.25,"neden":"Switch closed"}]
~~~

## Growing the library

After every reference and production, note the difference from the closest existing style in stil-adayi.json in the job folder: URL or job ID, time code, problem, new action, benefit and test result. A mere difference in colour is a variant. Rehearse a new movement or method on two topics and in both formats. Do not carry over the source's design.
For an approved permanent addition, follow the fields of an object in stiller.json: a unique short ASCII id, colours in the order background/text/accent. If a new movement or texture is needed, extend H or DOKU and the end values in scripts/stil.py. Add feedback that can be generalised to principles.md.
In the skill folder run python -B scripts/stil.py. Do not release with errors. Check the atlas, set up a sample with kur.py, and verify tempo, contrast, text overflow and sound with a short preview in both formats. Do not change existing ids.
