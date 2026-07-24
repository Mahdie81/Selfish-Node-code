import numpy as np
import random


class Node:
    def __init__(self, node_id, node_type="collaborative"):
        self.node_id = node_id
        # node_type: 'collaborative', 'fully_selfish', 'selectively_selfish'
        self.node_type = node_type

        # State: 0=Recovered/Normal, 1=Suspicious, 2=Offender, 3=Regretful
        self.state = 0

        # Parameters (normalized 0 to 1)
        self.credit = 1.0
        self.trust = 1.0
        self.resources = 1.0  # Buffer & Energy
        self.drop_rate = 0.0

        self.history = []  # Log of cooperation scores

    def update_resources(self):
        # Resource fluctuation
        if self.node_type == "selectively_selfish":
            # Selectively selfish nodes suffer from resource exhaustion
            self.resources = max(0.1, self.resources - random.uniform(0.05, 0.15))
        elif self.node_type == "fully_selfish":
            self.resources = 0.1
        else:
            self.resources = min(1.0, self.resources + random.uniform(0.01, 0.05))

    def evaluate_behavior(self):
        # Simulating dropping behavior
        if self.node_type == "fully_selfish":
            self.drop_rate = 0.9
        elif self.node_type == "selectively_selfish" and self.resources < 0.3:
            self.drop_rate = 0.7  # Drops due to low resources
        else:
            self.drop_rate = 0.05

    def calculate_cooperation_score(self, w=[0.3, 0.3, 0.2, 0.2]):
        # Formula: S_i = w1*C_i + w2*T_i + w3*R_i - w4*D_i
        score = w[0] * self.credit + w[1] * self.trust + w[2] * self.resources - w[3] * self.drop_rate
        self.history.append(score)
        return score

    def update_state(self, score, suspicious_threshold=0.5, offender_threshold=0.3):
        # State machine implementation
        if self.state == 0:  # Recovered / Normal
            if score < suspicious_threshold:
                self.state = 1  # Suspicious

        elif self.state == 1:  # Suspicious
            if score < offender_threshold:
                self.state = 2  # Offender
            elif score >= suspicious_threshold:
                self.state = 0  # Return to Normal

        elif self.state == 2:  # Offender
            # Regains cooperation signs
            if self.node_type != "fully_selfish" and score > offender_threshold:
                self.state = 3  # Regretful

        elif self.state == 3:  # Regretful
            # Recovery period check
            if score >= suspicious_threshold:
                self.state = 0  # Fully Recovered
                self.credit = min(1.0, self.credit + 0.2)  # Re-allocate credit
                self.trust = min(1.0, self.trust + 0.1)
            elif score < offender_threshold:
                self.state = 2  # Drop back to Offender


# Run a sample simulation step
if __name__ == "__main__":
    print("--- DTN Selfishness Detection Simulation ---")
    nodes = [
        Node(1, "collaborative"),
        Node(2, "fully_selfish"),
        Node(3, "selectively_selfish")
    ]

    steps = 5
    for t in range(steps):
        print(f"\nTime Step {t + 1}:")
        for node in nodes:
            node.update_resources()
            node.evaluate_behavior()
            score = node.calculate_cooperation_score()
            node.update_state(score)

            # Map state representation to labels
            state_labels = {0: "Recovered/Normal", 1: "Suspicious", 2: "Offender", 3: "Regretful"}
            print(f"Node {node.node_id} ({node.node_type:20s}) -> "
                  f"Score: {score:.2f} | State: {state_labels[node.state]}")
