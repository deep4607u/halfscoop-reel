"""Build a reel whose length and visuals follow a real voice recording.

  python agent/fit_audio.py IDEA_ID voice.mp3 marks.json out.mp4

marks.json holds the moments (seconds in the recording) the visuals must hit, for example for a quiz:
  {"t_opts":[4.0,5.0,6.6], "t_cd0":4.9, "t_rev":7.9, "end_card":13.6}
The video is as long as the voice (plus a short tail) and the voice is laid in at 0 s.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline  # noqa


def main(idea_id, audio, marks_path, out):
    ideas = pipeline.load_json(os.path.join(HERE, "ideas.json"))["ideas"]
    idea = next(i for i in ideas if i["id"] == idea_id)
    cfg = pipeline.load_json(os.path.join(HERE, "config.json"))
    state = pipeline.load_json(os.path.join(os.path.dirname(HERE), "state", "posted.json"), {"posts": []})
    style = pipeline.pick_style(cfg, state, idea)
    marks = json.load(open(marks_path))
    spec = json.loads(json.dumps(idea["spec"]))
    spec.update({"type": idea["template"], "accent": style["accent"], "intro": style["intro"], "seed": style["seed"],
                 "bpm": style["bpm"], "music_style": style.get("music", "classic"), "voice_engine": "none"})
    end_card = float(marks.pop("end_card"))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio]))
    spec.update(marks)
    spec["duration"] = round(max(end_card + 2.6, dur + 0.4), 1)
    spec["voice_file"] = os.path.abspath(audio)
    spec["voice_file_at"] = 0.0
    spec["voiceover"] = []
    with tempfile.TemporaryDirectory() as wd:
        notes = pipeline.render(spec, out, wd)
    print("rendered", out, "%.1fs (voice %.1fs)" % (spec["duration"], dur), notes)


if __name__ == "__main__":
    main(*sys.argv[1:5])
