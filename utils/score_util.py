import math

class ScoreUtil:
    tier_ranges = {
        "S": 9350,
        "A": [8200, 9350],
        "B": [6600, 8200],
        "C": [4400, 6600],
        "D": [0, 4400],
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
        
        final_score = (T_avg/time * 3_000) + (M_avg/turn_count * 8_000)
        
        return int(final_score)
    
    @classmethod
    def get_tier_from_score(cls, score):
        for rank, range in cls.tier_ranges.items():
            if rank == "S":
                if score > range: return "S"
            elif range[0] <= score <= range[1]:
                return rank
            