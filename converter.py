import json
import sys

from tenhou_log_utils.io import load_mjlog
from tenhou_log_utils.parser import parse_mjlog

from pathlib import Path

HTML_PREFIX = """<!DOCTYPE html>
<html><head>
  <meta charset="utf-8">
  <title>Mahjong Archive Player</title>
  <link rel="stylesheet" type="text/css" href="files/css/style.css">
  <script src="files/js/jquery-1.7.2.min.js"></script>
  <script src="files/js/dytem.js"></script>
  <script src="files/js/agari.js"></script>
  <script>
    allActions = `
"""

HTML_SUFFIX = """`.trim().split('\\n').map(s => JSON.parse(s))
    resourceDir = "files";
  </script>
  <script src="files/js/archive_player.js"></script>
</head><body>
  <div class="board">
    <div id="players" class="repeated player">
      <div class="ho">
        <div id="players.hoRows" class="repeated pai-row">
          <img id="players.hoRows.pais" class="repeated">
        </div>
      </div>
      <div class="tehai-container pai-row">
        <img id="players.tehais" class="repeated">
        <img id="players.tsumoPai" class="tsumo-pai">
      </div>
      <div class="furo-container pai-row">
        <span id="players.furos" class="repeated">
          <img id="players.furos.pais" class="repeated">
        </span>
      </div>
      <div class="player-footer"></div>
    </div>
    <div class="wanpais-container">
      <img id="wanpais" class="repeated">
    </div>
    <div id="light0" class="turn-light"></div>
    <div id="light1" class="turn-light"></div>
    <div id="light2" class="turn-light"></div>
    <div id="light3" class="turn-light"></div>
  </div>

  <div class="controller-container">
    <div>
      <select id="kyokuSelector"></select>
    </div>
    <div>
      <button id="prev-button">Prev</button>
      <button id="next-button">Next</button>
      <input id="action-id-label" type="text" size="3" value="0">
      <button id="go-button">Go</button>
      <button id="last-button" style="margin-left: 1em;">Last</button>
      <button id="show-results-button" disabled style="margin-left: 1em;">Show Results</button>
    </div>
    <div style="margin-top: 0.3em; margin-bottom: 0.3em;">
      <button id="prev-decision-button">Prev Decision</button>
      <button id="next-decision-button">Next Decision</button>
      <button id="extras-button" style="margin-left: 1em;">Extras ▼</button>
    </div>
    <div id="extras-panel" style="display:none;">
      <div class="separator"></div>
      <div>
        <button class="workspace-button" id="export-workspace-button">
          Export Workspace
        </button>
        <button class="workspace-button" id="import-workspace-button" style="margin-left:4px;">
          Import Workspace
        </button>
      </div>
      <br>
      <textarea id="workspace-text" style="display:none;" rows="4"cols="35"></textarea>
      <br>
      <button id="copy-workspace-button" class="workspace-button" style="display:none;">
        Copy
      </button>
      <button id="load-workspace-button" class="workspace-button" style="display:none;">
        Load
      </button>
      <div id="workspace-status"></div>
      <div class="separator"></div>
    </div>
    <div style="margin-bottom: 0.3em;">
      <label>
        <input type="checkbox" id="show-opponent-hands-checkbox">
        Show opponent hands
      </label>
    </div>
    <table border="0">
      <tr>
        <th>#</th>
        <th>Name</th>
        <th>Score</th>
        <th><button id="viewpoint-button">Viewpoint</button></th>
      </tr>
      <tr id="playerInfos" class="repeated">
        <td id="playerInfos.index"></td>
        <td id="playerInfos.name"></td>
        <td id="playerInfos.score"></td>
        <td id="playerInfos.viewpoint"></td>
      </tr>
    </table>
    <div><pre id="action-label"></pre></div>
    <pre id="decision-label"></pre>
    <div id="decision-buttons"></div>
    <div id="selected-choice"></div>
    <pre id="display-results"></pre>
    <div id="log-label" class="log-label"></div>
  </div>

</body></html>
"""

if len(sys.argv) != 2:
    sys.exit("Usage: python3 converter.py INPUT.mjlog")

input_filename = sys.argv[1]
input_name = Path(input_filename).stem
output_filename = f"mjai-output.{input_name}.html"

def tenhou_to_mjai(tile):
    tile = int(tile)

    # aka dora
    if tile == 16:
        return "5mr"
    if tile == 52:
        return "5pr"
    if tile == 88:
        return "5sr"

    t = tile // 4

    if t < 9:
        return f"{t + 1}m"

    if t < 18:
        return f"{t - 9 + 1}p"

    if t < 27:
        return f"{t - 18 + 1}s"

    honors = [
        "E",  # east
        "S",  # south
        "W",  # west
        "N",  # north
        "P",  # haku
        "F",  # hatsu
        "C",  # chun
    ]

    return honors[t - 27]


#with open(input_filename, encoding="utf-8") as f:
#    game = json.load(f)

game = parse_mjlog(load_mjlog(input_filename))

events = []

last_draw = [None, None, None, None]

# The tile-number instead of string format.
last_discard_tile = None 

names = [
    p["name"]
    for p in game["meta"]["UN"]
]

events.append({
    "type": "start_game",
    "names": names
})

for kyoku in game["rounds"]:

    for ev in kyoku:

        tag = ev["tag"]
        d = ev["data"]

        if tag == "INIT":

            tehais = []
            for hand in d["hands"]:
                tehais.append([tenhou_to_mjai(x) for x in hand])

            events.append({
                "type": "start_kyoku",
                "bakaze": ["E", "S", "W", "N"][d["round"] // 4],
                "kyoku": d["round"] % 4,
                "honba": d["combo"],
                "kyotaku": d["reach"],
                "oya": d["oya"],
                "scores": d["scores"],
                "dora_marker": tenhou_to_mjai(d["dora"]),
                "tehais": tehais
            })

        elif tag == "DRAW":

            player = d["player"]
            tile = tenhou_to_mjai(d["tile"])

            last_draw[player] = tile

            events.append({
                "type": "tsumo",
                "actor": player,
                "pai": tile
            })

        elif tag == "DISCARD":

            player = d["player"]
            tile = tenhou_to_mjai(d["tile"])

            events.append({
                "type": "dahai",
                "actor": player,
                "pai": tile,
                "tsumogiri": tile == last_draw[player]
            })

            last_draw[player] = None
            last_discard_tile = d["tile"]

        elif tag == "REACH":

            if d["step"] == 1:
                events.append({
                    "type": "reach",
                    "actor": d["player"]
                })

            elif d["step"] == 2:
                events.append({
                    "type": "reach_accepted",
                    "actor": d["player"],
                    "scores": d["scores"]
                })

        elif tag == "DORA":

            events.append({
                "type": "dora",
                "dora_marker": tenhou_to_mjai(d["hai"])
            })

        elif tag == "RYUUKYOKU":

            events.append({
                "type": "ryukyoku"
            })

        elif tag == "AGARI":

            events.append({
                "type": "hora",
                "actor": d["winner"]
            })

        elif tag == "CALL":
            
            # For chi, pon, minkan
            call_type = d["call_type"]
            
            called_tile = tenhou_to_mjai(last_discard_tile)

            consumed_ids = d["mentsu"].copy()
            if (last_discard_tile in consumed_ids): 
                consumed_ids.remove(last_discard_tile)

            consumed = [tenhou_to_mjai(x) for x in consumed_ids]

            if call_type == "Chi":
                last_draw[d["caller"]] = None
                events.append({
                    "type": "chi",
                    "actor": d["caller"],
                    "target": d["callee"],
                    "pai": called_tile,
                    "consumed": consumed
                })

            elif call_type == "Pon":
                last_draw[d["caller"]] = None
                events.append({
                    "type": "pon",
                    "actor": d["caller"],
                    "target": d["callee"],
                    "pai": called_tile,
                    "consumed": consumed
                })

            elif call_type == "MinKan":
                last_draw[d["caller"]] = None
                events.append({
                    "type": "daiminkan",
                    "actor": d["caller"],
                    "target": d["callee"],
                    "pai": called_tile,
                    "consumed": consumed
                })

            elif call_type == "AnKan":
                last_draw[d["caller"]] = None
                tile = tenhou_to_mjai(d["mentsu"][0])

                if tile in ["5m", "5mr"]:
                    consumed = ["5mr", "5m", "5m", "5m"]

                elif tile in ["5p", "5pr"]:
                    consumed = ["5pr", "5p", "5p", "5p"]

                elif tile in ["5s", "5sr"]:
                    consumed = ["5sr", "5s", "5s", "5s"]

                else:
                    consumed = [tile] * 4
                    
                events.append({
                    "type": "ankan",
                    "actor": d["caller"],
                    "consumed": consumed
                })

            elif call_type == "KaKan":
                pai_for_kakan = last_draw[d["caller"]]
                last_draw[d["caller"]] = None
                consumed.remove(pai_for_kakan)
                events.append({
                    "type": "kakan",
                    "actor": d["caller"],
                    "pai": pai_for_kakan,
                    "consumed": consumed
                })

            else:
                print("Unknown call type:", call_type)

        elif tag == "BYE":

            pass

    events.append({
        "type": "end_kyoku"
    })

events.append({
    "type": "end_game"
})

with open(output_filename, "w", encoding="utf-8") as f:
    f.write(HTML_PREFIX)

    for e in events:
        f.write(json.dumps(e, separators=(",", ":")))
        f.write("\n")

    f.write(HTML_SUFFIX)

print(f"Wrote {output_filename}")