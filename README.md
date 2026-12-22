# ChimeShift game audio starter

Switch music as a player explores, fights and faces a boss. The quiet keys, driving drums and faster bass all follow the same four-bar melody. Try it in a browser or plug the scene into Godot 4.

**[Download the starter kit](https://github.com/ProjectVStudio/chimeshift-game-audio-starter/archive/refs/heads/main.zip)** · [Make your own melody in ChimeShift](https://chimeshift.projectvstudio.chatgpt.site/?utm_source=github&utm_medium=referral&utm_campaign=game_audio_starter&utm_content=readme_top)

Includes three music loops, a victory cue and two sound effects. The six WAVs and code are [MIT licensed](#licence).

[![Play the 14-second Godot demo with Explore, Battle, Boss and Victory](media/scene-preview.png)](media/ChimeShift-Scene-Switching.mp4)

**[Hear the scene changes in Godot · 14 seconds](media/ChimeShift-Scene-Switching.mp4)** · [Hear a full song in ChimeShift · 41 seconds](media/ChimeShift-Full-Song.mp4)

The first video uses the Godot mix from this project. Watch the function calls as the scene changes every four seconds. Listen for the pickup over the keys and the dash over the drums. The [video notes](media/README.md) include timings. If a player doesn't open, download the MP4 and play it locally.

## Try the soundboard in 30 seconds

Extract the entire ZIP before opening the player. Open **[Web/index.html](Web/index.html)** from the extracted folder. Click **Explore**, then **Battle** and **Boss**. Press **Pickup** during a loop. Finish with **Victory**.

Everything plays locally. No account or installed game engine is needed for the web example. If local files are blocked, run the following command from the folder containing this README, then open [the local player](http://127.0.0.1:8000/Web/). Press Ctrl+C in the terminal to stop the server.

~~~sh
python -m http.server 8000 --bind 127.0.0.1
~~~

## What to listen for

| Control | File | Length | Behaviour |
| --- | --- | ---: | --- |
| Explore | [explore.wav](audio/explore.wav) | 8 s | Keys, soft chords and sustained bass. Repeats. |
| Battle | [battle.wav](audio/battle.wav) | 8 s | Drums and moving bass enter. Repeats. |
| Boss | [boss.wav](audio/boss.wav) | 8 s | Faster bass and a second rhythmic line. Repeats. |
| Victory | [victory.wav](audio/victory.wav) | 1.5 s | Replaces the music and ends once. |
| Pickup | [pickup.wav](audio/pickup.wav) | 0.40 s | Two-note chime over the current scene. |
| Dash | [dash.wav](audio/dash.wav) | 0.48 s | Short sweep over the current scene. |

The loops share a tempo of 120 BPM in 4/4 and a D minor melody. Selecting the current loop again leaves it playing. Switching scenes starts the new cue at its first beat. Changes are immediate, so they can land between beats during gameplay. The web example fades out the old cue over 140 ms. Browser and hardware buffering can affect how a loop sounds at the join.

## Connect your game

### Browser

Keep [Web/music.js](Web/music.js), [Web/index.html](Web/index.html) and the sibling audio directory together. From the example page call `setMusic('explore')` on a user click or tap. Call `setMusic('battle')` when an enemy appears, `playEffect('pickup')` on collection and `setMusic('victory')` when the wave ends. Call `stopAll()` on exit. If you move the page, adjust the audio paths in music.js.

### Godot 4

1. Import [project.godot](project.godot) from the repository root. Leave the six WAVs at their original sample rate.
2. Press F5 and try all seven buttons. Each calls `select_sound` in [Godot/main.gd](Godot/main.gd).
3. In your own scene, call the method on the demo node. For example, if you instance it as a child called `SceneMusic`, connect these callbacks to your game events.

~~~gdscript
func on_boss_appears() -> void:
    $SceneMusic.select_sound("Boss")

func on_coin_collected() -> void:
    $SceneMusic.select_sound("Pickup")

func on_boss_defeated() -> void:
    $SceneMusic.select_sound("Victory")
~~~

The music and each effect have separate players. The script sets the WAV loop range on a copy at runtime. To run the automated check, use these commands from the root folder. Replace `godot` with the path to your executable if necessary.

~~~sh
godot --headless --path . --import
godot --headless --path . -- --smoke
~~~

The test checks scene selection, overlapping effects, Boss looping, Victory ending and Stop all. Allow about 12 seconds after import. With the supplied clips it prints `Scene controls, repeat and one-shot completion passed.` and exits with code zero. If you change clip lengths, update the test timers.

## Build a melody in ChimeShift

[Watch one note grow into a full song · 41 seconds](media/ChimeShift-Full-Song.mp4)

The second film shows a different piece made with ChimeShift. At 0:08, a seven-note phrase starts a continuous 16-bar performance. At 0:28, listen for the highlight. To play along, open [ChimeShift on itch.io](https://projectvstudio.itch.io/chimeshift?utm_source=github&utm_medium=referral&utm_campaign=game_audio_starter&utm_content=full_song), click **Run tool**, then choose **Restore tune**, **Piano**, **Cinema**, **Lift** and **120 BPM**. Press **Play song**. To compare with one note, clear the grid and tap A3 in the first column.

For your own game, try [the full ChimeShift editor](https://chimeshift.projectvstudio.chatgpt.site/?utm_source=github&utm_medium=referral&utm_campaign=game_audio_starter&utm_content=full_editor) or use WAVs you already have permission to use. Learn how to [match music across scenes](https://chimeshift.projectvstudio.chatgpt.site/guides/matching-tracks.html?utm_source=github&utm_medium=referral&utm_campaign=game_audio_starter&utm_content=matching_guide) and [prepare a repeating loop](https://chimeshift.projectvstudio.chatgpt.site/guides/ten-second-loop.html?utm_source=github&utm_medium=referral&utm_campaign=game_audio_starter&utm_content=loop_guide). Keep the filenames above when swapping clips locally. If you redistribute the code or WAVs, include [LICENSE](LICENSE). Check the rights for replacement music before sharing a repository.

## Rebuild and verify

The six original WAVs were synthesized specifically for this example from the score in [tools/sounds.py](tools/sounds.py). They use mono, 16-bit PCM at 24 kHz. Try changing the melody in BARS or adjusting the drum positions. Run these commands with Python 3.9 or later. No third-party packages are required.

~~~sh
python tools/check.py
python tools/sounds.py render-test
~~~

The first command checks the six shipped files, sample counts, signal levels, boundary steps and expected source references. The second renders a new set to a separate folder and refuses to overwrite existing WAVs. Listen to the new set before swapping it in.

**Playback checklist**

- Play each scene for more than eight seconds. Listen for a steady pulse at the join.
- Tap the active scene during a phrase. The tune should continue.
- Change scenes rapidly and trigger an effect. The old music should clear while the effect plays.
- Trigger Victory twice. The second tap should restart the ending. Wait for silence.
- Stop all during a loop with an effect playing. Both should stop.

## Test coverage

| Example | What has been checked |
| --- | --- |
| Browser | Local playback, loop joins, rapid scene changes, effects, Victory and Stop all. |
| Godot 4.5.1 | Project import, automated playback check and recordings from the engine mixer. All three music cues repeated at eight seconds. |

## Licence

The [MIT licence](LICENSE) covers the toolkit code, documentation and the six original WAVs in `audio/`. Keep the copyright and licence notice when redistributing them.

The [two videos and preview image](media/README.md), ChimeShift branding, editor and catalogue are outside this grant. The [editor terms](https://chimeshift.projectvstudio.chatgpt.site/terms) apply separately. Check the rights for any audio you add.
