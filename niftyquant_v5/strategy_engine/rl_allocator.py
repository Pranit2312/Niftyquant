import numpy as np

class RLAllocator:

    def __init__(self):

        self.weights = np.array([0.33,0.33,0.34])

    def update(self, rewards):

        rewards = np.array(rewards)

        self.weights = self.weights + 0.05 * rewards

        self.weights = np.maximum(self.weights,0)

        self.weights = self.weights / np.sum(self.weights)

    def get_weights(self):

        return self.weights