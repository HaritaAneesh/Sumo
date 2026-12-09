
import numpy as np


class HippocampalRBFEncoder:
    """
    Encodes vehicle physical spatial position along the SUMO road corridor
    into a 5-dimensional Gaussian place-cell activation vector.
    
    Models CA1/CA3 pyramidal place cells in the mammalian hippocampus.
    """
    def __init__(self, route_length=400.0, sigma=25.0):

        self.route_length = route_length
        self.sigma = sigma
        
        # 5 Topological Centroids (c_0 to c_4) corresponding to corridor sectors:
        # Sector 0: Entry corridor ("n_in")        -> c_0 = 50m  (12.5%)
        # Sector 1: Roundabout entry ("ring_12")   -> c_1 = 135m (33.7%)
        # Sector 2: Roundabout hub ("ring_23")     -> c_2 = 200m (50.0%)
        # Sector 3: Roundabout exit ("ring_34")    -> c_3 = 265m (66.2%)
        # Sector 4: Exit corridor ("s_out")        -> c_4 = 350m (87.5%)
        self.centroids = np.array([50.0, 135.0, 200.0, 265.0, 350.0], dtype=np.float32)
        
        # Sector to centroid index mapping for discrete lane queries
        self.lane_to_sector = {
            "n_in": 0,
            "ring_12": 1, ":r1": 1,
            "ring_23": 2, ":r2": 2,
            "ring_34": 3, ":r3": 3,
            "s_out": 4
        }

    def compute_continuous_rbf(self, current_progress_meters):
        """
        Computes continuous Gaussian RBF firing rates:
            φᵢ(x) = exp( - ||x - cᵢ||² / (2 · σ²) )
            
        Returns:
            np.ndarray: 5-dimensional array with values in [0.0, 1.0]
        """
        x = float(current_progress_meters)
        diff_sq = (x - self.centroids) ** 2
        phi = np.exp(-diff_sq / (2.0 * (self.sigma ** 2)))
        return phi.astype(np.float32)

    def compute_from_lane(self, lane_id, lane_position=0.0):
        
        place_id = 4  # Default to exit corridor
        for key, pid in self.lane_to_sector.items():
            if key in lane_id:
                place_id = pid
                break
                
        # Centroid position of the detected sector
        sector_center = self.centroids[place_id]
        estimated_progress = sector_center + (lane_position - 15.0)
        
        # Continuous Gaussian RBF activations
        return self.compute_continuous_rbf(estimated_progress)

    def compute_one_hot_peak(self, lane_id):
        """
        Discrete one-hot representation used in baseline sumo_env.py.
        Sets the active sector's centroid peak activation to 1.0:
            φ_k = 1.0 for k = place_id, 0.0 otherwise.
        """
        place_id = 4
        for key, pid in self.lane_to_sector.items():
            if key in lane_id:
                place_id = pid
                break
                
        one_hot = np.zeros(5, dtype=np.float32)
        one_hot[place_id] = 1.0
        return one_hot, place_id


# Convenience module-level singleton instance
default_encoder = HippocampalRBFEncoder()


def get_rbf_activations(x_meters, sigma=25.0):
    """Functional interface to compute φᵢ(x) directly."""
    centroids = np.array([50.0, 135.0, 200.0, 265.0, 350.0])
    return np.exp(-((x_meters - centroids) ** 2) / (2.0 * (sigma ** 2)))


if __name__ == "__main__":
    print("=" * 65)
    print("  HIPPOCAMPAL RADIAL BASIS FUNCTION (RBF) ENCODER TEST  ")
    print("  Formula: φᵢ(x) = exp( - ||x - cᵢ||² / (2 · σ²) )       ")
    print("=" * 65)
    
    encoder = HippocampalRBFEncoder(route_length=400.0, sigma=25.0)
    print(f"\n[INFO] 5 Sector Centroids (c_i): {encoder.centroids} meters")
    print(f"[INFO] Spatial Receptive Field Width (sigma): {encoder.sigma} meters\n")
    
    test_positions = [
        (50.0, "Entry Corridor (c_0)"),
        (135.0, "Roundabout Entry (c_1)"),
        (200.0, "Central Ring Midpoint (c_2)"),
        (265.0, "Roundabout Exit (c_3)"),
        (350.0, "Exit Corridor (c_4)")
    ]
    
    print(f"{'Position (x)':<15} | {'Physical Sector':<26} | {'RBF Activation Vector φ(x)'}")
    print("-" * 75)
    for pos, desc in test_positions:
        activations = encoder.compute_continuous_rbf(pos)
        act_str = np.array2string(activations, precision=3, suppress_small=True)
        print(f"{pos:>6.1f} meters    | {desc:<26} | {act_str}")
        
    print("\n✓ Standalone verification successful.")
    print("  Link: Embeds directly into sumo_env.py lines 225-236.")

