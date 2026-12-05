"""Write a Kdenlive project (.kdenlive = MLT XML) from an edit list.

    python tools/build_project.py edits/ep01.json   -> projects/ep01.kdenlive

Layout written: one video track (V1) + one audio track (A1), clips laid
end to end. Per-clip: trims, fade from/to black, audio gain and fades.
Sequence (master) effects, so they cover every clip: series LUT, grain,
vignette, letterbox bars. Everything stays editable in Kdenlive.
"""
import json
import os
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def p(path):  # absolute, forward slashes
    return os.path.abspath(os.path.join(ROOT, path)).replace("\\", "/")


def probe_frames(path, fps):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return int(float(out.stdout.strip()) * fps)


def props(el, d):
    for k, v in d.items():
        e = ET.SubElement(el, "property", name=k)
        e.text = str(v)
    return el


def filt(parent, fid, service, kid, d, inout=None):
    attrs = {"id": fid}
    if inout:
        attrs["in"], attrs["out"] = str(inout[0]), str(inout[1])
    f = ET.SubElement(parent, "filter", attrs)
    props(f, {"mlt_service": service, "kdenlive_id": kid, **d,
              "kdenlive:collapsed": 0})
    return f


def build(spec):
    fps, W, H = spec["fps"], spec["width"], spec["height"]
    seq_uuid = "{%s}" % uuid.uuid4()
    doc_uuid = "{%s}" % uuid.uuid4()
    mlt = ET.Element("mlt", {"LC_NUMERIC": "C", "producer": "main_bin",
                             "version": "7.43.0", "root": ROOT.replace("\\", "/")})
    ET.SubElement(mlt, "profile", {
        "description": f"HD {H}p {fps} fps", "width": str(W), "height": str(H),
        "progressive": "1", "sample_aspect_num": "1", "sample_aspect_den": "1",
        "display_aspect_num": "16", "display_aspect_den": "9",
        "frame_rate_num": str(fps), "frame_rate_den": "1", "colorspace": "709"})

    # ---- bin clips + per-track timeline instances
    bin_entries, v_entries, a_entries = [], [], []
    fid = 0
    pos = 0
    for i, c in enumerate(spec["clips"]):
        src = p(c["src"])
        length = probe_frames(src, fps)
        kid = str(10 + i)
        base = {"length": length, "eof": "pause", "resource": src,
                "mlt_service": "avformat-novalidate", "seekable": 1,
                "audio_index": 1, "video_index": 0, "mute_on_pause": 0,
                "kdenlive:id": kid, "kdenlive:clip_type": 0,
                "kdenlive:folderid": -1,
                "kdenlive:clipname": os.path.basename(src)}
        b = ET.SubElement(mlt, "chain", {"id": f"chain{i}_bin", "out": str(length - 1)})
        props(b, base)
        bin_entries.append((b.get("id"), length))
        for kind in ("v", "a"):
            t = ET.SubElement(mlt, "chain", {"id": f"chain{i}_{kind}", "out": str(length - 1)})
            props(t, {**base,
                      "set.test_audio": 1 if kind == "v" else 0,
                      "set.test_image": 0 if kind == "v" else 1})
        v_entries.append((f"chain{i}_v", c, kid))
        a_entries.append((f"chain{i}_a", c, kid))
        pos += c["out"] - c["in"] + 1
    total = pos

    # ---- black background track
    black = ET.SubElement(mlt, "producer", {"id": "black_track", "in": "0", "out": str(total - 1)})
    props(black, {"length": 2147483647, "eof": "continue", "resource": "black",
                  "aspect_ratio": 1, "mlt_service": "color", "kdenlive:playlistid": "black_track",
                  "mlt_image_format": "rgba", "set.test_audio": 0})

    def track(tid, entries, audio):
        pl = []
        for n in range(2):  # Kdenlive keeps two playlists per track
            pl_el = ET.SubElement(mlt, "playlist", {"id": f"{tid}_pl{n}"})
            if audio:
                props(pl_el, {"kdenlive:audio_track": 1})
            pl.append(pl_el)
        nonlocal_fid = [0]
        for prod, c, kid in (entries if entries else []):
            e = ET.SubElement(pl[0], "entry", {"producer": prod, "in": str(c["in"]), "out": str(c["out"])})
            props(e, {"kdenlive:id": kid})
            last = c["out"] - c["in"]
            if audio:
                if spec.get("audio_gain_db"):
                    filt(e, f"{tid}_gain{nonlocal_fid[0]}", "volume", "volume",
                         {"level": f"00:00:00.000={spec['audio_gain_db']}"})
                if c.get("fade_in"):
                    filt(e, f"{tid}_afi{nonlocal_fid[0]}", "volume", "fadein",
                         {"gain": 0, "end": 1, "window": 75, "max_gain": "20dB"},
                         (0, c["fade_in"] - 1))
                if c.get("fade_out"):
                    filt(e, f"{tid}_afo{nonlocal_fid[0]}", "volume", "fadeout",
                         {"gain": 1, "end": 0, "window": 75, "max_gain": "20dB"},
                         (last - c["fade_out"] + 1, last))
            # picture fades are NOT put on clips: the look (LUT lifts black,
            # vignette shades it) would run after them and show an oval in
            # the black. They live at the end of the master chain instead.
            nonlocal_fid[0] += 1
        tr = ET.SubElement(mlt, "tractor", {"id": tid, "in": "0", "out": str(total - 1)})
        tp = {"kdenlive:trackheight": 69, "kdenlive:timeline_active": 1,
              "kdenlive:collapsed": 0, "kdenlive:track_name": "",
              "kdenlive:thumbs_format": "", "kdenlive:audio_rec": ""}
        if audio:
            tp["kdenlive:audio_track"] = 1
        props(tr, tp)
        for pe in pl:
            ET.SubElement(tr, "track", {"producer": pe.get("id"), **({"hide": "video"} if audio else {"hide": "audio"})})
        if audio:
            filt(tr, f"{tid}_vol", "volume", "volume", {"window": 75, "max_gain": "20dB", "level": 0, "channel_mask": -1, "internal_added": 237})
            filt(tr, f"{tid}_pan", "panner", "panner", {"channel": -1, "split": "", "start": 0.5, "internal_added": 237})
            filt(tr, f"{tid}_meter", "audiolevel", "audiolevel", {"iec_scale": 0, "dbpeak": 1, "disable": 1, "internal_added": 237})
        return tid

    a1 = track("tractor_a1", a_entries, True)
    v1 = track("tractor_v1", v_entries, False)

    # ---- sequence
    seq = ET.SubElement(mlt, "tractor", {"id": seq_uuid, "in": "0", "out": str(total - 1)})
    props(seq, {
        "kdenlive:uuid": seq_uuid, "kdenlive:clipname": spec["name"],
        "kdenlive:sequenceproperties.hasAudio": 1, "kdenlive:sequenceproperties.hasVideo": 1,
        "kdenlive:sequenceproperties.activeTrack": 1, "kdenlive:sequenceproperties.tracksCount": 2,
        "kdenlive:sequenceproperties.documentuuid": doc_uuid,
        "kdenlive:sequenceproperties.verticalzoom": 1, "kdenlive:sequenceproperties.zoom": 6,
        "kdenlive:sequenceproperties.zonein": 0, "kdenlive:sequenceproperties.zoneout": 75,
        "kdenlive:sequenceproperties.position": 0, "kdenlive:sequenceproperties.scrollPos": 0,
        "kdenlive:sequenceproperties.audioTarget": 1, "kdenlive:sequenceproperties.videoTarget": 2,
        "kdenlive:sequenceproperties.disablepreview": 0, "kdenlive:sequenceproperties.tracks": 2,
        "kdenlive:duration": total, "kdenlive:maxduration": total,
        "kdenlive:producer_type": 17, "kdenlive:id": "3", "kdenlive:clip_type": 0,
        "kdenlive:folderid": 2, "kdenlive:control_uuid": seq_uuid, "kdenlive:file_hash": "",
    })
    ET.SubElement(seq, "track", {"producer": "black_track"})
    ET.SubElement(seq, "track", {"producer": a1})
    ET.SubElement(seq, "track", {"producer": v1})
    t = ET.SubElement(seq, "transition", {"id": "mix_a1"})
    props(t, {"a_track": 0, "b_track": 1, "mlt_service": "mix", "kdenlive_id": "mix",
              "internal_added": 237, "always_active": 1, "accepts_blanks": 1, "sum": 1})
    t = ET.SubElement(seq, "transition", {"id": "comp_v1"})
    props(t, {"a_track": 0, "b_track": 2, "compositing": 0, "distort": 0, "rotate_center": 0,
              "mlt_service": "qtblend", "kdenlive_id": "qtblend", "internal_added": 237,
              "always_active": 1})

    # ---- sequence (master) effects: the series look
    L = spec["look"]
    filt(seq, "look_lut", "avfilter.lut3d", "avfilter.lut3d",
         {"av.file": p(L["lut"]), "av.interp": "tetrahedral"})
    v = L["vignette"]
    filt(seq, "look_vignette", "vignette", "vignette",
         {"radius": v["radius"], "smooth": v["smooth"], "opacity": v["opacity"],
          "x": 0.5, "y": 0.5, "mode": 0})
    # ffmpeg noise: temporal, level-neutral grain (MLT "grain" brightens the image)
    filt(seq, "look_grain", "avfilter.noise", "avfilter.noise",
         {"av.alls": L["grain"], "av.allf": "t"})
    # fade from / to black for the whole sequence, after the look
    fi = spec["clips"][0].get("fade_in", 0)
    fo = spec["clips"][-1].get("fade_out", 0)
    if fi or fo:
        keys = [f"0={0 if fi else 1}"]
        if fi:
            keys.append(f"{fi - 1}=1")
        if fo:
            keys.append(f"{total - fo}=1")
            keys.append(f"{total - 1}=0")
        filt(seq, "look_fade", "brightness", "brightness", {"level": ";".join(keys)})
    bar = L["letterbox"]
    for name, y in (("top", 0), ("bottom", H - bar)):
        filt(seq, f"look_bar_{name}", "avfilter.drawbox", "avfilter.drawbox",
             {"av.x": 0, "av.y": y, "av.w": W, "av.h": bar, "av.color": "0x000000ff",
              "av.t": bar, "av.replace": 0,
              "kdenlive:fakerect": f"0 {y} {W} {bar}"})

    # ---- bin
    main = ET.SubElement(mlt, "playlist", {"id": "main_bin"})
    props(main, {
        "kdenlive:folder.-1.2": "Sequences", "kdenlive:sequenceFolder": 2,
        "kdenlive:docproperties.version": "1.1",
        "kdenlive:docproperties.uuid": doc_uuid,
        "kdenlive:docproperties.activetimeline": seq_uuid,
        "kdenlive:docproperties.opensequences": seq_uuid,
        "kdenlive:docproperties.profile": f"atsc_{H}p_{fps}",
        "kdenlive:docproperties.audioChannels": 2,
        "kdenlive:docproperties.kdenliveversion": "26.08.3",
        "kdenlive:docproperties.seekOffset": 30000,
        "kdenlive:docproperties.enableproxy": 0,
        "kdenlive:docproperties.previewextension": "",
        "kdenlive:docproperties.previewparameters": "",
        "kdenlive:docproperties.uuid_hash": "",
        "xml_retain": 1,
    })
    ET.SubElement(main, "entry", {"producer": seq_uuid, "in": "0", "out": "0"})
    for bid, length in bin_entries:
        ET.SubElement(main, "entry", {"producer": bid, "in": "0", "out": str(length - 1)})

    proj = ET.SubElement(mlt, "tractor", {"id": "tractor_project", "in": "0", "out": str(total - 1)})
    props(proj, {"kdenlive:projectTractor": 1})
    ET.SubElement(proj, "track", {"producer": seq_uuid, "in": "0", "out": str(total - 1)})
    return mlt, total


def main():
    spec_path = sys.argv[1]
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    mlt, total = build(spec)
    ET.indent(mlt, " ")
    out = os.path.join(ROOT, "projects", spec["name"] + ".kdenlive")
    ET.ElementTree(mlt).write(out, encoding="utf-8", xml_declaration=True)
    print(f"wrote {out}  ({total} frames = {total / spec['fps']:.2f}s)")


if __name__ == "__main__":
    main()
