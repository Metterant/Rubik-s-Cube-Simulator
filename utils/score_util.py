import json
import os
import tempfile
from pathlib import Path

class ScoreUtil:
    tier_ranges = {
        "S": 9350,
        "A": [8200, 9350],
        "B": [6600, 8200],
        "C": [4400, 6600],
        "D": [1, 4400],
    }
    
    @classmethod
    def calculate_final_score(cls, time, turn_count, criteria = "pll"):
        """
        This calculation aims to weight more on turning efficiency, which means that
        the less turns there are, the more score you can get. This incentivizes solving 
        with minimal moves.
        
        Avg number of moves to solve for: M_avg
        - White Cross: 6
        - F2L: 26 -> Cummulative: 32
        - OLL: 10 -> Cummulative: 42
        - PLL: 12 -> Cummulative: 54
        
        Average time to solve for (using this program): T_avg
        - White Cross: 10s
        - F2L: 45s
        - OLL: 65s
        - PLL: 85s
        
        The formula: T_avg/time * 3,000 + M_avg/turn_count * 8,000

        Tiers:
        - S: 9350+
        - A: 8200 -> 9350-
        - B: 6600 -> 8200-
        - C: 4400 -> 6600-
        - D: 0 -> 4400-

        """
        M_avg = 54
        T_avg = 85
        match criteria:
            case "white_cross":
                M_avg = 6
                T_avg = 10
            case "f2l":
                M_avg = 32
                T_avg = 45
            case "oll":
                M_avg = 42
                T_avg = 65
            case "pll":
                M_avg = 54
                T_avg = 85
            case "jperm_challenge":
                M_avg = 2000
                T_avg = 6000
        
        if time == 0: return 0
        
        final_score = (T_avg/time * 3_000) + (M_avg/turn_count * 8_000)
        
        return int(final_score)
    
    @classmethod
    def get_tier_from_score(cls, score):
        for rank, range in cls.tier_ranges.items():
            if rank == "S":
                if score > range: return "S"
            elif range[0] <= score <= range[1]:
                return rank
            
    @classmethod
    def ensure_scores_file(cls, path=None):
        if path is None:
            path = Path(__file__).resolve().parents[1] / "data" / "scores.json"
        else:
            path = Path(path)
            
        defaults = {
            level: {"score": 0, "rank": "NA", "average_time": "NA"}
            for level in ("white_cross", "f2l", "oll", "pll", "jperm_challenge")
        }
        
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            data = {}
        
        if not isinstance(data, dict):
            data = {}
        
        # Create a repaired `scores` object that restores malformed entries with defaults
        repaired = {}
        for level, default in defaults.items():
            entry = data.get(level, {})
            if not isinstance(entry, dict):
                entry = {}
                
            score = entry.get("score", default["score"])
            if type(score) is not int or score < 0:
                score = default["score"]
            
            rank = "NA" if score == 0 else cls.get_tier_from_score(score) or "NA"

            average_time = entry.get("average_time", "NA")
            
            repaired[level] =  {"score": score, "rank": rank, "average_time": average_time}
        
        # Restore the file if there is inconsistency
        if data != repaired:
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path = None
            try:
                with tempfile.NamedTemporaryFile(
                    "w", encoding="utf-8", dir=path.parent, delete=False
                ) as file:
                    json.dump(repaired, file, indent=2)
                    file.write("\n")
                    temporary_path = Path(file.name)
                    
                os.replace(temporary_path, path)
            finally:
                if temporary_path and temporary_path.exists():
                    temporary_path.unlink()

        return repaired
    
    @classmethod
    def save_score(cls, level, score, time):
        scores = cls.ensure_scores_file()
        
        if level not in scores:
            raise ValueError(f"Unknown Level: {level}")
        
        # avg_time = scores.get("average_time", "NA")
        # if type(avg_time) != float:
        #     avg_time = 
        # else:
        #     avg_time
            
        
        scores[level] = {
            "score": score,
            "rank": cls.get_tier_from_score(score) or "NA",
            "average_time": time,
        }
        
        path = Path(__file__).resolve().parents[1] / "data" / "scores.json"
        with path.open("w", encoding="utf-8") as file:
            json.dump(scores, file, indent=2)
            file.write("\n")