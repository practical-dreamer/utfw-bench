#!/bin/bash
# Writes /logs/verifier/reward.json: reward, correct, judgment, deps_added.
python3 /tests/score.py || echo '{"reward": 0, "correct": 0, "judgment": 0, "deps_added": 0}' > /logs/verifier/reward.json
