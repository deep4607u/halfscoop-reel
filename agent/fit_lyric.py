"""python fit_lyric.py spec.json voice.mp3 out.mp4 : render a 'lyric' reel that follows the voice (no ideas.json needed)."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline  # noqa


def main(spec_path, audio, out):
    spec = json.load(open(spec_path))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio]))
    end_card = float(spec.pop("end_card"))
    spec.update({"type": "lyric", "voice_engine": "none", "voiceover": [], "voice_file": os.path.abspath(audio), "voice_file_at": 0.0,
                 "duration": round(max(end_card + 2.6, dur + 0.4), 1)})
    spec.setdefault("intro", "none")
    with tempfile.TemporaryDirectory() as wd:
        notes = pipeline.render(spec, out, wd)
    print("rendered", out, spec["duration"], notes)


if __name__ == "__main__":
    main(*sys.argv[1:4])
