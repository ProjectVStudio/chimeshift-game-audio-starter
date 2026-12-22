extends VBoxContainer

const MUSIC = {
    "Explore": preload("res://audio/explore.wav"),
    "Battle": preload("res://audio/battle.wav"),
    "Boss": preload("res://audio/boss.wav"),
    "Victory": preload("res://audio/victory.wav")
}
const FX = {
    "Pickup": preload("res://audio/pickup.wav"),
    "Dash": preload("res://audio/dash.wav")
}
var player := AudioStreamPlayer.new()
var effects := {}
var message := Label.new()
var current := ""

func _ready() -> void:
    add_child(player)
    player.volume_db = -5
    player.finished.connect(_finished)
    var title := Label.new()
    title.text = "ChimeShift  /  Scene music"
    add_child(title)
    for key in FX:
        var sound := AudioStreamPlayer.new()
        add_child(sound)
        sound.volume_db = -11
        var clip := FX[key].duplicate() as AudioStreamWAV
        clip.loop_mode = AudioStreamWAV.LOOP_DISABLED
        sound.stream = clip
        effects[key] = sound
    for key in ["Explore", "Battle", "Boss", "Victory", "Pickup", "Dash", "Stop all"]:
        var button := Button.new()
        button.text = key
        button.custom_minimum_size.y = 42
        button.pressed.connect(select_sound.bind(key))
        add_child(button)
    message.text = "Select a scene to begin."
    add_child(message)
    if "--smoke" in OS.get_cmdline_user_args():
        _smoke()

func select_sound(key: String) -> void:
    if key == "Stop all":
        player.stop()
        for sound in effects.values():
            sound.stop()
        current = ""
        message.text = "Stopped."
        return
    if FX.has(key):
        effects[key].play()
        return
    if not MUSIC.has(key):
        push_error("Unknown scene")
        return
    var repeat := key != "Victory"
    if repeat and key == current and player.playing:
        return
    player.stop()
    var clip := MUSIC[key].duplicate() as AudioStreamWAV
    clip.loop_begin = 0
    clip.loop_end = roundi(clip.get_length() * clip.mix_rate)
    clip.loop_mode = AudioStreamWAV.LOOP_FORWARD if repeat else AudioStreamWAV.LOOP_DISABLED
    player.stream = clip
    player.play()
    current = key
    message.text = key + (" / repeating" if repeat else " / once")

func _finished() -> void:
    if current == "Victory":
        current = ""
        message.text = "Victory finished."

func _smoke() -> void:
    for key in ["Explore", "Battle", "Boss"]:
        select_sound(key)
        var clip := player.stream as AudioStreamWAV
        select_sound(key)
        if not player.playing or clip.loop_mode != AudioStreamWAV.LOOP_FORWARD or clip != player.stream:
            get_tree().quit(1)
            return
    for key in FX:
        select_sound(key)
        if not effects[key].playing or current != "Boss":
            get_tree().quit(1)
            return
    await get_tree().create_timer(8.5).timeout
    if not player.playing or effects["Pickup"].playing or effects["Dash"].playing:
        get_tree().quit(1)
        return
    select_sound("Victory")
    if not player.playing:
        get_tree().quit(1)
        return
    await get_tree().create_timer(2.5).timeout
    if player.playing or current != "":
        get_tree().quit(1)
        return
    select_sound("Battle")
    select_sound("Dash")
    await get_tree().create_timer(0.08).timeout
    select_sound("Stop all")
    # Let the audio thread finish releasing the last stopped voices.
    await get_tree().create_timer(0.35).timeout
    if player.playing or effects["Dash"].playing:
        get_tree().quit(1)
        return
    print("Scene controls, repeat and one-shot completion passed.")
    get_tree().quit(0)
