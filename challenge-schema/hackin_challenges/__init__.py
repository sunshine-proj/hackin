"""Challenge definitions: manifest schema, Compose policy, and loader.

Shared by the control plane and the provisioning service so that both apply the
same rules. It only reads files and never talks to Docker.
"""

from hackin_challenges.loader import FLAG, Challenge, LoadResult, Problem, load_challenges
from hackin_challenges.manifest import CheckValidator, FlagValidator
from hackin_challenges.paths import LearningPath

__all__ = [
    "FLAG",
    "Challenge",
    "CheckValidator",
    "FlagValidator",
    "LearningPath",
    "LoadResult",
    "Problem",
    "load_challenges",
]
